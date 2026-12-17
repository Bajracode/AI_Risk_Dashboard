import streamlit as st
import pandas as pd


def show_documentation():
    st.title('Systems Analysis Case Study')
    st.caption('AI-Powered Business Risk Intelligence Dashboard')
    st.write('This case study documents the existing dashboard through source-code review. Requirements and tests describe intended behavior; runtime verification is tracked separately.')
    st.header('1. System Overview')
    st.write('A Streamlit application that accepts CSV or synthetic sample data, selects numerical features, applies Isolation Forest or Local Outlier Factor, and presents anomaly labels, summary metrics, conditional charts, filtered records and CSV exports. Anomalies are not proof of fraud.')
    st.header('2. System Workflow Diagram')
    st.graphviz_chart('''digraph {
      rankdir=TB; node [shape=box];
      Start [shape=oval]; Source [label="Select dataset",shape=diamond]; Upload [label="Upload CSV"]; Sample [label="Generate sample dataset"]; Check [label="Data available?",shape=diamond]; Stop [label="Display information and stop",shape=oval]; Settings [label="Select model and settings"]; Model [label="Fit model on numerical columns"]; Labels [label="Assign anomaly labels"]; Metrics [label="Display full-dataset metrics and insights"]; Filters [label="Apply available filters"]; Results [label="Display filtered charts and results"]; Export [label="Download CSV",shape=oval];
      Start -> Source; Source -> Upload; Source -> Sample; Upload -> Check; Sample -> Check; Check -> Stop [label="No"]; Check -> Settings [label="Yes"]; Settings -> Model -> Labels -> Metrics -> Filters -> Results -> Export;
    }''')
    st.header('3. Data Flow Diagram')
    st.graphviz_chart('''digraph {
      rankdir=TB; node [shape=box]; User [label="User (external entity)"]; Generator [label="1. Generate sample data",shape=ellipse]; Load [label="2. Load dataset",shape=ellipse]; Data [label="In-memory DataFrame",shape=cylinder]; Model [label="3. Select numeric features and detect anomalies",shape=ellipse]; Labeled [label="Labeled DataFrame",shape=cylinder]; Summary [label="4. Aggregate summary and insights",shape=ellipse]; Filter [label="5. Filter records",shape=ellipse]; Output [label="6. Render charts/table and serialize CSV",shape=ellipse];
      User -> Load [label="CSV"]; User -> Generator [label="Sample choice"]; Generator -> Load [label="Synthetic rows"]; Load -> Data; Data -> Model [label="Numeric features"]; User -> Model [label="Model settings"]; Data -> Labeled [label="Original records"]; Model -> Labeled [label="Yes/No labels"]; Labeled -> Summary; Labeled -> Filter; User -> Filter [label="Filter criteria"]; Filter -> Output; Summary -> User [label="Metrics and insights"]; Output -> User [label="Charts, table, CSV"];
    }''')
    st.caption('Logical data flow. DataFrames are in memory, not persistent databases.')
    st.header('4. Functional Requirements')
    requirements = [
        ('FR-001','Accept a CSV or generate a Fraud, Transactions or IoT sample; prompt when no dataset is available.'),
        ('FR-002','Allow selection of Isolation Forest or LOF and their configurable contamination and model parameters.'),
        ('FR-003','Analyze numerical columns and assign Yes/No anomaly labels to each record.'),
        ('FR-004','Display total records, anomaly count, anomaly percentage and charts appropriate to available columns.'),
        ('FR-005','Provide applicable filters and export the currently filtered records, including anomaly labels, as CSV.')]
    st.table(pd.DataFrame(requirements, columns=['ID','Requirement']))
    st.header('5. User Stories and Acceptance Criteria')
    stories = [
        ('US-001 | FR-001','As an analyst, I want to load a dataset so I can investigate records.', ['A valid numeric CSV loads and its row count is displayed.','Selecting a sample generates 300 Fraud, 400 Transactions or 250 IoT records.','Without a CSV in upload mode, the app prompts for a file.']),
        ('US-002 | FR-002, FR-003, FR-004','As an analyst, I want to configure an anomaly detection model so I can inspect unusual records.', ['Both models can be selected.','Every compatible input record receives a Yes or No label.','The anomaly count equals the number of Yes labels before filtering.']),
        ('US-003 | FR-005','As an analyst, I want to filter and export records so I can continue investigating them.', ['Selecting a merchant restricts the results table to that merchant.','The exported CSV matches the filtered table and includes the Anomaly column.','Full-dataset metrics remain based on unfiltered data.'])]
    for title, story, criteria in stories:
        st.subheader(title); st.write(story)
        for item in criteria: st.markdown('- '+item)
    st.header('6. Functional Test Cases')
    tests = [
        ('TC-001','FR-001, FR-003','Upload CSV with 30 rows and two finite numeric columns.','30 records; 30 Yes/No labels.'),
        ('TC-002','FR-001','Upload a text-only CSV with 30 rows.','A clear validation message rather than an exception (desired behavior).'),
  ('TC-003','FR-002–004','Select Sample: Fraud and Isolation Forest with default settings.','300 records; labeled results; counts and percentage agree.'),
        ('TC-004','FR-002–004','Select Sample: IoT and LOF with default settings.','250 records; labeled results; timestamp chart appears.'),
        ('TC-005','FR-005','Select Transactions; select one merchant; download results.','CSV matches filtered table; all records belong to selected merchant.')]
    for tid, req, steps, expected in tests:
        with st.expander(tid+' | '+steps):
            st.write('Requirements: '+req); st.write('Expected: '+expected)
            st.selectbox('Execution status',['Not run','Pass','Fail','Blocked'],key=tid+'_status')
            st.text_area('Actual result / evidence',key=tid+'_actual')
    records = [{'Test ID':t[0],'Requirements':t[1],'Steps':t[2],'Expected':t[3],'Status':st.session_state[t[0]+'_status'],'Actual':st.session_state[t[0]+'_actual']} for t in tests]
    st.download_button('Download test execution log',pd.DataFrame(records).to_csv(index=False),'test_execution_log.csv','text/csv')
    st.caption('Test entries are session-local. Download the log to preserve your evidence. No tests have been claimed as executed by default.')
    st.header('7. Defect Log')
    defects = [
        ('BUG-001','CSV without numerical features','TC-002','Validate numerical feature count before fitting.'),
        ('BUG-002','CSV parsing exceptions are unhandled','Additional test needed','Catch parser and encoding errors; display a clear message.'),
        ('BUG-003','CSV dates are not parsed into datetime types','Additional test needed','Allow explicit date parsing and test date boundaries.'),
        ('BUG-004','Pie colors follow unique order, not count order','Additional test needed','Map colors using value_counts().index.'),
        ('BUG-005','LOF can fail with one record','Additional test needed','Require at least two rows and clamp neighbors to row count minus one.'),
        ('BUG-006','Empty filtered data may break charts or sliders','Additional test needed','Guard empty results and constant slider bounds.'),
        ('BUG-007','Dashboard title contains Intelligencejob typo','Visual inspection','Correct the title.')]
    df = pd.DataFrame(defects,columns=['ID','Source review finding','Related test','Proposed resolution']); df['Status']='Open — not retested'
    st.dataframe(df,hide_index=True,use_container_width=True)
    st.download_button('Download defect log',df.to_csv(index=False),'defect_log.csv','text/csv')
