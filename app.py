import streamlit as st
from datetime import datetime, timezone
from PIL import Image
import io

st.set_page_config(page_title='SIPMS Demo', page_icon='🏭', layout='wide')
MACHINES = ['DEMO-01','DEMO-02','DEMO-03','DEMO-04','DEMO-05','DEMO-06']

def compare(ref, injection, robot):
    if not injection.strip() or not robot.strip():
        return 'NOT VERIFIED'
    return 'RECIPE MATCH' if (injection.strip(),robot.strip()) == (ref['Injection'],ref['Robot']) else 'MISMATCH'

if 'masters' not in st.session_state:
    st.session_state.masters = {m: {'Project':f'Demo Product {i+1}', 'Injection':f'DEMO-INJ-{i+1:02}', 'Robot':f'DEMO-ROB-{i+1:02}'} for i,m in enumerate(MACHINES)}
if 'history' not in st.session_state:
    st.session_state.history = []
masters = st.session_state.masters
history = st.session_state.history
st.title('🏭 SIPMS | Demo Edition')
st.caption('V0.2 • Fictional data only • Manual recipe comparison • Not for production')
st.warning('Public demonstration: use fictional images and operator aliases only. No company data. Session data is temporary.')
page = st.sidebar.radio('Menu',['Dashboard','Operator Upload','Master Parameter','Inspection History'])

def preview(file):
    if file is None: return None
    try:
        with Image.open(io.BytesIO(file.getvalue())) as im:
            if im.width * im.height > 12000000: raise ValueError('Image too large')
            im.thumbnail((1200,1200))
            result = im.convert('RGB')
        st.image(result,width=350)
        return result
    except Exception:
        st.error('Invalid or oversized image.'); return None

if page == 'Dashboard':
    demo = st.toggle('Show sample results',value=True)
    rows=[]
    for i,m in enumerate(MACHINES):
        latest=next((r for r in reversed(history) if r['Machine']==m),None)
        status=['RECIPE MATCH','MISMATCH','RECIPE MATCH','OVERDUE','RECIPE MATCH','NOT VERIFIED'][i] if demo else 'NOT VERIFIED'
        stamp='Simulated' if demo else 'No upload'
        if latest:
            status=latest['Status'] if latest['Reference']==masters[m] else 'NOT VERIFIED'
            stamp=latest['Time']
        rows.append({'Machine':m,'Project':masters[m]['Project'],'Status':status,'Last upload (UTC)':stamp})
    cols=st.columns(4)
    for col,label,n in zip(cols,['Machines','Recipe match','Mismatch','Pending / overdue'],[len(rows),sum(r['Status']=='RECIPE MATCH' for r in rows),sum(r['Status']=='MISMATCH' for r in rows),sum(r['Status'] in ['OVERDUE','NOT VERIFIED'] for r in rows)]): col.metric(label,n)
    st.subheader('Machine monitoring')
    st.dataframe(rows,hide_index=True,use_container_width=True)
    st.bar_chart({s:sum(r['Status']==s for r in rows) for s in ['RECIPE MATCH','MISMATCH','OVERDUE','NOT VERIFIED']})
    st.caption('Sample overdue is illustrative; no automatic overdue timer. Recipe match is not numerical compliance.')
elif page == 'Master Parameter':
    m=st.selectbox('Machine',MACHINES); ref=masters[m]
    with st.form('master-'+m):
        new={k:st.text_input(k,v) for k,v in ref.items() if k in ['Project','Injection','Robot']}
        f=st.file_uploader('Fictional reference injection image',type=['png','jpg','jpeg','webp'])
        g=st.file_uploader('Fictional reference robot image',type=['png','jpg','jpeg','webp'])
        if st.form_submit_button('Save demo reference'):
            if all(v.strip() for v in new.values()):
                masters[m]=new; st.success('Demo reference saved in this session.')
            else: st.error('Complete all fields.')
    preview(f); preview(g)
    st.caption('Reference images are preview only; not retained. No approval workflow.')
elif page == 'Operator Upload':
    m=st.selectbox('Machine',MACHINES); ref=masters[m]; st.write(ref['Project'])
    st.write('Demo reference:',ref['Injection'],ref['Robot'])
    op=st.text_input('Fictional operator alias',value='DEMO-OP')
    shift=st.radio('Shift',['1','2','3'],horizontal=True)
    f=st.file_uploader('Injection screenshot (dummy only)',type=['png','jpg','jpeg','webp']); aimg=preview(f)
    g=st.file_uploader('Robot screenshot (dummy only)',type=['png','jpg','jpeg','webp']); bimg=preview(g)
    a=st.text_input('Injection recipe (manual transcription)'); b=st.text_input('Robot recipe (manual transcription)')
    if st.button('Submit demo inspection',type='primary'):
        if aimg is None or bimg is None or not op.strip(): st.error('Both valid demo images and alias required.')
        else:
            status=compare(ref,a,b)
            history.append({'Machine':m,'Time':datetime.now(timezone.utc).isoformat(timespec='seconds'),'Operator':op,'Shift':shift,'Injection':a,'Robot':b,'Status':status,'Reference':ref.copy()})
            st.write('Result:',status); st.success('Saved to session history. Open Dashboard to see the result.')
else:
    st.dataframe([{k:v for k,v in r.items() if k!='Reference'} for r in reversed(history)],use_container_width=True)
    if not history: st.info('No demo submissions yet.')
