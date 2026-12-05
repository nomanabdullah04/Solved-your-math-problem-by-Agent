import ast
import operator as op
import re
from dotenv import load_dotenv
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_classic.callbacks import StreamlitCallbackHandler
from langchain_classic.chains import LLMChain
from langchain_classic.prompts import PromptTemplate
from langchain_community.utilities import WikipediaAPIWrapper
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool
from langchain_groq import ChatGroq
import streamlit as st
from style import apply_custom_theme, render_footer

load_dotenv()
apply_custom_theme()

st.set_page_config(
    page_title="Text To Math Problem Solver And Data Search Assistant",
    page_icon=":material/calculate:",
)
st.title("Text To Math Problem Solver And Data Search Assistant")

with st.sidebar:
    groq_api_key = st.text_input(label="Groq API Key", type="password")
    lang_mode = st.selectbox(
        "Response Language / ভাষা",
        options=["Auto (Match Question)", "Bangla (বাংলা)", "English"],
        index=0,
    )

if not groq_api_key.strip():
    st.info("Please add your Groq API key to continue")
    st.stop()

clean_api_key = groq_api_key.strip().encode("ascii", "ignore").decode("ascii")


def has_bangla(text: str) -> bool:
    return bool(re.search(r"[\u0980-\u09FF]", text))


def resolve_language(question: str, mode: str) -> str:
    if mode == "Bangla (বাংলা)":
        return "Bangla (বাংলা)"
    if mode == "English":
        return "English"
    return "Bangla (বাংলা)" if has_bangla(question) else "English"


llm = ChatGroq(
    model="openai/gpt-oss-120b",
    groq_api_key=clean_api_key,
    temperature=0.3,
)

wiki_en = WikipediaAPIWrapper(lang="en", top_k_results=3, doc_content_chars_max=1500)
wiki_bn = WikipediaAPIWrapper(lang="bn", top_k_results=3, doc_content_chars_max=1500)


@tool
def wikipedia_search(query: str) -> str:
    """Search Wikipedia in Bangla or English for factual information, people, places, and concepts."""
    clean_q = query.strip().strip('"').strip("'")
    if has_bangla(clean_q):
        bn_res = wiki_bn.run(clean_q)
        if bn_res and "No good Wikipedia Search Result" not in bn_res:
            return bn_res
    return wiki_en.run(clean_q)


_OPS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.FloorDiv: op.floordiv,
    ast.Pow: op.pow,
    ast.Mod: op.mod,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
}


def _eval_expr(node: ast.AST) -> float | int:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval_expr(node.left), _eval_expr(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval_expr(node.operand))
    raise ValueError("Unsupported arithmetic expression.")


@tool
def calculator(expression: str) -> str:
    """Evaluate a pure arithmetic expression like '1200 * 0.85' or '(25 + 35) / 2'."""
    cleaned = expression.strip().strip('"').strip("'").replace(",", "")
    tree = ast.parse(cleaned, mode="eval")
    result = _eval_expr(tree.body)
    return str(result)


reasoning_template = """
You are an assistant tasked with solving mathematical, logic, and reasoning questions.
Arrive at the solution step by step with a clear, point-wise explanation.
Write your final response in {target_language}.

Question: {question}
Answer:
"""
reasoning_prompt = PromptTemplate(
    input_variables=["question", "target_language"],
    template=reasoning_template,
)
reasoning_chain = LLMChain(llm=llm, prompt=reasoning_prompt)


@tool
def reasoning_tool(question: str) -> str:
    """Solve multi-step logic, word problems, and reasoning questions with a point-wise explanation."""
    target_lang = resolve_language(question, lang_mode)
    return reasoning_chain.run(question=question, target_language=target_lang)


tools = [wikipedia_search, calculator, reasoning_tool]

agent_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            (
                "You are a helpful assistant that solves math problems, answers logic/reasoning "
                "questions, and searches Wikipedia. Use your tools whenever helpful, and always "
                "write your final answer in the requested language."
            ),
        ),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ]
)

agent = create_tool_calling_agent(llm=llm, tools=tools, prompt=agent_prompt)
assistant_agent = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! আমি গণিত, লজিক/রিজনিং এবং Wikipedia সার্চে সাহায্য করতে পারি। "
                "আপনি বাংলা বা ইংরেজিতে প্রশ্ন করতে পারেন।"
            ),
        }
    ]

for msg in st.session_state.messages:
    if msg["role"] == "assistant":
        st.chat_message("assistant").write(msg["content"])
    else:
        st.chat_message("user").write(msg["content"])

question = st.chat_input("Ask your question here (Bangla / English)...")

if question:
    target_lang = resolve_language(question, lang_mode)
    st.session_state.messages.append({"role": "user", "content": question})
    st.chat_message("user").write(question)

    localized_input = (
        f"{question}\n\n"
        f"[Important: Write the final answer clearly in {target_lang}.]"
    )

    with st.chat_message("assistant"):
        st_cb = StreamlitCallbackHandler(st.container(), expand_new_thoughts=False)
        result = assistant_agent.invoke(
            {"input": localized_input},
            config={"callbacks": [st_cb]},
        )
        response = result["output"] if isinstance(result, dict) else str(result)
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.write(response)
        st.success("Response generated successfully!")

render_footer()