import streamlit as st
from allocation import calculate_recommendations

st.set_page_config(
    page_title="Student Mode",
    page_icon=":material/account_balance_wallet:",
    layout="wide"
)
st.title("Student Mode", text_alignment="center")
st.caption(
    "A student allowance budgeting prototype.",
    text_alignment="center"
)

left_space, survey_area, right_space = st.columns([1, 2, 1])



st.session_state.setdefault("survey_step", 0)
st.session_state.setdefault("survey_answers", {})

if st.session_state.survey_step < 5:
    with survey_area:
        with st.container(border=False):
            survey_heading = st.subheader("Quick Survey", text_alignment= "center")
            if st.session_state.survey_step == 0:
                wifi_options = ["Yes", "No"]

                st.markdown(
                    "Is Wi-Fi available where you study?",
                    text_alignment="center"
                )    

                wifi_answer = st.segmented_control(
                    "Wi-Fi availability",
                    wifi_options,
                    key="wifi_answer",
                    label_visibility= "collapsed",
                    width="stretch"
                    
                )

                if wifi_answer is not None:
                    st.session_state.survey_answers["wifi_available"] = wifi_answer
                    st.session_state.survey_step += 1
                    st.rerun()

            elif st.session_state.survey_step == 1:
                data_intensity_options = ["High", "Medium", "Low"]

                st.markdown(
                    "How Intensive is your data use?",
                    text_alignment="center"
                )    

                intensity_answer = st.segmented_control(
                    "Data_Usage",
                    data_intensity_options,
                    key= "intensity_answer",
                    label_visibility= "collapsed",
                    width= "stretch"
                )
                if intensity_answer is not None:
                    st.session_state.survey_answers["data_intensity"] = intensity_answer
                    st.session_state.survey_step += 1
                    st.rerun()

            elif st.session_state.survey_step == 2:
                allowance_reliability_options = ["Frequent", "Occasional", "Rare"]

                st.markdown(
                    "How regularly does your allowance arrive on time? ",
                    text_alignment="center"
                )  

                allowance_answer = st.segmented_control(
                    "allowance reliability",
                    allowance_reliability_options,
                    key= "allowance_answer",
                    label_visibility= "collapsed",
                    width ="stretch"
                )
                if allowance_answer is not None:
                    st.session_state.survey_answers["allowance_answer"] = allowance_answer
                    st.session_state.survey_step += 1
                    st.rerun()

            elif st.session_state.survey_step == 3:
                transportation_rate_options = ["Frequent", "Occasional", "Rare"]

                st.markdown(
                    "How often do you commute? ",
                    text_alignment="center"
                )  

                transport_answer = st.segmented_control(
                    "transportation rate",
                    transportation_rate_options,
                    key= "transport_answer",
                    label_visibility= "collapsed",
                    width= "stretch"
                )
                if  transport_answer is not None:
                    st.session_state.survey_answers["transport_answer"] =  transport_answer
                    st.session_state.survey_step += 1
                    st.rerun()

            elif st.session_state.survey_step == 4:
                medical_coverage_options = ["Yes", "No"]

                st.markdown(
                    "Are medical costs covered by family, insurance, school? ",
                    text_alignment="center"
                )  

                medical_answer = st.segmented_control(
                    "medical coverage",
                    medical_coverage_options,
                    key= "medical_answer",
                    label_visibility= "collapsed",
                    width= "stretch"
                )
                if  medical_answer is not None:
                    st.session_state.survey_answers["medical_answer"] =  medical_answer
                    st.session_state.survey_step += 1
                    st.rerun()
                


if st.session_state.survey_step == 5:
    with st.form("allowance_form"):
        allowance = st.number_input("Enter your monthly allowance: ", 
                    min_value=0, 
                    step=1, 
                    key="allowance", 
                    placeholder="Enter your allowance here")
        days = st.number_input(
                    "How many days should this allowance last?",
                    min_value=1,
                    step=1,
                    key="days",
                    placeholder="For example: 31",
                    )
        submitted = st.form_submit_button("Submit") 
    daily_allowance = allowance / days if days > 0 else 0 
    if submitted:
        (
            wifi_available,
            data_intensity_rate,
            reliability_rate,
            transport_rate,
            medical_covered
        ) = calculate_recommendations(
        st.session_state.survey_answers["wifi_available"],
        st.session_state.survey_answers["data_intensity"],
        st.session_state.survey_answers["allowance_answer"],
        st.session_state.survey_answers["transport_answer"],
        st.session_state.survey_answers["medical_answer"]
        )
        st.success(f"Your monthly allowance is: ₦{allowance:,.2f}")
        st.info(f"This allowance will last for {days} days.")
        st.info(f"Your daily allowance is: ₦{daily_allowance:,.2f}")