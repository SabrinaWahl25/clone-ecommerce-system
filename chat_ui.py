"""Streamlit chat interface and session state."""
import os
import pandas as pd
import streamlit as st
from assistant import MODEL, EXAMPLES, answer


def secret(name, default=''):
    if os.getenv(name):
        return os.environ[name]
    try:
        return st.secrets.get(name, default)
    except (FileNotFoundError, KeyError):
        return default


def render_reply(reply):
    st.markdown(reply['text'])
    if reply['rows']:
        frame = pd.DataFrame(reply['rows'])
        st.dataframe(frame.style.format({'Revenue (€)': '€{:,.2f}', 'AOV (€)': '€{:,.2f}', 'Orders': '{:,}'}), hide_index=True)
        series = frame.set_index(reply['group'])['Revenue (€)']
        if reply.get('breakdown') == 'day':
            series.index = pd.to_datetime(series.index)
            st.line_chart(series)
        else:
            st.bar_chart(series)
    st.caption(reply['mode'])


def render_chat(data, yesterday):
    st.header('AI Sales Assistant')
    st.caption(f"Ask about sales from {data.date.min():%d %b %Y} to {yesterday:%d %b %Y}. Chat uses the whole dataset; specify region/category in your question. Each question is independent of previous messages and the dashboard filters.")
    mode = st.radio('Assistant mode', ['Local demo (free, no key)', 'OpenAI API'], horizontal=True)
    key = ''
    model = MODEL
    if mode == 'OpenAI API':
        configured = secret('OPENAI_API_KEY')
        key = st.text_input('OpenAI API key', type='password', placeholder='sk-…', help='Your key stays in this app session and is not written to a file.') or configured
        model = st.text_input('OpenAI model', value=secret('OPENAI_MODEL', MODEL)) or MODEL
        st.caption('OpenAI API usage may cost money. Only your question, available dates and filter names are sent to OpenAI, not the CSV or computed sales figures.')
        if not key:
            st.warning('Enter an API key to use AI mode, or choose Local demo mode.')
    else:
        st.info('Local demo uses predefined language rules, not an AI model. Switch to OpenAI API for the assignment’s actual AI integration.')
    if 'sales_chat' not in st.session_state:
        st.session_state.sales_chat = []
    with st.expander('Example questions', expanded=not st.session_state.sales_chat):
        for example in EXAMPLES:
            st.markdown(f'- {example}')
    if st.button('Clear chat', key='clear_sales_chat'):
        st.session_state.sales_chat = []
    for exchange in st.session_state.sales_chat:
        with st.chat_message('user'):
            st.write(exchange['question'])
        with st.chat_message('assistant'):
            render_reply(exchange['reply'])
    question = st.chat_input('Ask about store revenue…', key='sales_question', disabled=mode == 'OpenAI API' and not key, max_chars=500)
    if question and question.strip():
        with st.chat_message('user'):
            st.write(question)
        with st.chat_message('assistant'):
            with st.spinner('Calculating from sales data…'):
                reply = answer(question, data, yesterday, api_key=key, model=model)
            render_reply(reply)
        st.session_state.sales_chat.append({'question':question, 'reply':reply})
