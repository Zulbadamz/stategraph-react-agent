import uuid,streamlit as st
from dotenv import load_dotenv
from src.graph import Graph,openai_planner
load_dotenv(); st.set_page_config(page_title='State Graph Agent',layout='wide'); st.title('Enterprise State-Graph ReAct Agent'); st.caption('All operations are simulated. No real transfers or infrastructure changes.')
if 'thread' not in st.session_state: st.session_state.thread=uuid.uuid4().hex
if st.sidebar.button('New session'): st.session_state.thread=uuid.uuid4().hex
st.sidebar.code(st.session_state.thread); g=Graph(openai_planner); tid=st.session_state.thread; s=g.load(tid)
repeat=st.checkbox('Inject repeated failing tool'); prompt=st.text_area('Operator request','Check the error rate on auth-service')
try:
    if st.button('Run agent',disabled=bool(s['pending_approval'])): s=g.start(tid,prompt,repeat)
    if s['pending_approval']:
        p=s['pending_approval']; st.warning('PAUSED: HUMAN APPROVAL — HIGH RISK'); st.json(p)
        a,b=st.columns(2)
        if a.button('Approve Action'): s=g.resume(tid,p['ticket'],'APPROVED'); st.rerun()
        if b.button('Reject Action'): s=g.resume(tid,p['ticket'],'REJECTED'); st.rerun()
except Exception as e: st.error('Execution failed: '+type(e).__name__)
st.sidebar.metric('Iterations',s['iteration_count']); st.sidebar.write('Active node',s['node']); st.write(' → '.join(s['trace']))
for m in s['messages']:
    if m['role'] in ('user','assistant') and m.get('content'): st.chat_message(m['role']).write(m['content'])
with st.expander('Checkpoint state / tool observations'): st.json(s)
