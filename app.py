import streamlit as st
from allocation import (
    calculate_recommendations,
    recommendation_limits,
    commitment_function,
    allocation_function
)
from budget_service import (
    create_confirmed_budget,
    get_budget_with_allocations,
    get_or_create_demo_user,
    record_spending
)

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

if st.session_state.survey_step >= 6:
    st.caption(
        f"Allowance: ₦{st.session_state['total_allowance']:,.2f} "
        f"for {st.session_state['budget_days']} days",
        text_alignment="center"
    )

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
                    min_value=1, 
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
        st.session_state["recommendations"] = recommendation_limits(
            allowance,
            wifi_available,
            data_intensity_rate,
            reliability_rate,
            transport_rate,
            medical_covered
        )
        st.session_state["total_allowance"] = allowance
        st.session_state["budget_days"] = days
        st.session_state.survey_step += 1
        st.rerun()


if st.session_state.survey_step == 6:
    with survey_area:
        st.subheader("Internet allocation", text_alignment="center")

        internet_recommendation = (
            st.session_state["recommendations"]["internet"]
        )

        st.info(
            f"Recommended: ₦{internet_recommendation['recommended']:,.2f}\n\n"
            f"Maximum: ₦{internet_recommendation['maximum']:,.2f}"
        )
        internet_allocation = st.number_input(
            "How much do you want to allocate for internet?",
            min_value=0.0,
            max_value=float(internet_recommendation["maximum"]),
            value=float(internet_recommendation["recommended"]),
            step=500.0,
            key="internet_allocation"
        )
        if st.button("Continue to transport", width="stretch"):
            st.session_state["selected_allocations"] = {
                "internet": internet_allocation
            }
            st.session_state["survey_step"] = 7
            st.rerun()
if st.session_state.survey_step == 7:
    with survey_area:
        st.subheader("Transport allocation", text_alignment="center")

        transport_recommendation = (
            st.session_state["recommendations"]["transport"]
        )

        st.info(
            f"Recommended: ₦{transport_recommendation['recommended']:,.2f}\n\n"
            f"Maximum: ₦{transport_recommendation['maximum']:,.2f}"
        )

        transport_allocation = st.number_input(
            "How much do you want to allocate for transport?",
            min_value=0.0,
            max_value=float(transport_recommendation["maximum"]),
            value=float(transport_recommendation["recommended"]),
            step=500.0,
            key="transport_allocation"
        )

        if st.button("Continue to emergency funds", width="stretch"):
            st.session_state["selected_allocations"]["transport"] = (
                transport_allocation
            )
            st.session_state["survey_step"] = 8
            st.rerun()

if st.session_state.survey_step == 8:
    with survey_area:
        st.subheader("Emergency reserve", text_alignment="center")

        emergency_recommendation = (
            st.session_state["recommendations"]["emergency"]
        )

        st.info(
            f"Recommended: ₦{emergency_recommendation['recommended']:,.2f}\n\n"
            f"Maximum: ₦{emergency_recommendation['maximum']:,.2f}"
        )

        emergency_allocation = st.number_input(
            "How much do you want to reserve for emergencies?",
            min_value=0.0,
            max_value=float(emergency_recommendation["maximum"]),
            value=float(emergency_recommendation["recommended"]),
            step=500.0,
            key="emergency_allocation"
        )

        if st.button("Continue to medical reserve", width="stretch"):
            st.session_state["selected_allocations"]["emergency"] = (
                emergency_allocation
            )
            st.session_state["survey_step"] = 9
            st.rerun()

if st.session_state.survey_step == 9:
    with survey_area:
        st.subheader("Medical reserve", text_alignment="center")

        medical_recommendation = (
            st.session_state["recommendations"]["medical"]
        )

        st.info(
            f"Recommended: ₦{medical_recommendation['recommended']:,.2f}\n\n"
            f"Maximum: ₦{medical_recommendation['maximum']:,.2f}"
        )

        medical_allocation = st.number_input(
            "How much do you want to reserve for medical needs?",
            min_value=0.0,
            max_value=float(medical_recommendation["maximum"]),
            value=float(medical_recommendation["recommended"]),
            step=500.0,
            key="medical_allocation"
        )

        if st.button("View my budget", width="stretch"):
            st.session_state["selected_allocations"]["medical"] = (
                medical_allocation
            )
            st.session_state["survey_step"] = 10
            st.rerun()

if st.session_state.survey_step == 10:
    with survey_area:
        st.subheader("Your budget summary", text_alignment="center")

        selected = st.session_state["selected_allocations"]

        try:
            feeding_balance, protected_total = commitment_function(
                st.session_state["total_allowance"],
                selected["internet"],
                selected["transport"],
                selected["emergency"],
                selected["medical"]
            )

            daily_feeding_budget = allocation_function(
                feeding_balance,
                st.session_state["budget_days"]
            )

        except ValueError as error:
            st.error(error)
            st.stop()

        st.success("Your budget has been created.")

        st.write(
            f"Total allowance: ₦{st.session_state['total_allowance']:,.2f}"
        )
        st.write(f"Internet: ₦{selected['internet']:,.2f}")
        st.write(f"Transport: ₦{selected['transport']:,.2f}")
        st.write(f"Emergency reserve: ₦{selected['emergency']:,.2f}")
        st.write(f"Medical reserve: ₦{selected['medical']:,.2f}")
        st.write(f"Protected total: ₦{protected_total:,.2f}")
        st.write(f"Feeding balance: ₦{feeding_balance:,.2f}")
        st.write(f"Daily feeding budget: ₦{daily_feeding_budget:,.2f}")
        with st.container(horizontal_alignment="center"):
            if st.button("Select Budget", width="stretch"):
                try:
                    user_id = st.session_state.get("user_id")

                    if user_id is None:
                        user_id = get_or_create_demo_user()
                        st.session_state["user_id"] = user_id

                    budget_id = create_confirmed_budget(
                        user_id=user_id,
                        total_allowance=st.session_state["total_allowance"],
                        duration_days=st.session_state["budget_days"],
                        feeding_balance=feeding_balance,
                        daily_feeding_budget=daily_feeding_budget,
                        selected_allocations=selected
                    )

                    st.session_state["budget_id"] = budget_id
                    st.session_state["survey_step"] = 11
                    st.rerun()

                except ValueError as error:
                    st.error(error)
            else:
                if st.button("Go back to adjust allocations", width="stretch"):
                    st.session_state["survey_step"] = 6
                    st.rerun()

if st.session_state.survey_step == 11:
    with survey_area:
        st.subheader("Budget selected", text_alignment="center")
        st.success("Your budget has been saved successfully.")

        if st.button("Start using my budget", width="stretch"):
            st.session_state["survey_step"] = 12
            st.rerun()


if st.session_state.survey_step == 12:
    with survey_area:
        st.subheader("My budget", text_alignment="center")
        spending_message = st.session_state.pop(
        "spending_message",
        None
        )

        if spending_message is not None:
            st.toast(spending_message)

        try:
            budget_data = get_budget_with_allocations(
                st.session_state["budget_id"]
            )

            allocations = budget_data["allocations"]
            feeding = allocations["feeding"]

            with st.container(border=True):
                st.markdown("**Today's feeding allowance**")
                st.write(
                    f"You can spend "
                    f"₦{feeding['daily_available']:,.2f} today."
                )
                st.caption(
                    f"Daily allocation: ₦{feeding['daily_limit']:,.2f} "
                    f"| Spent today: ₦{feeding['spent_today']:,.2f}"
                )

            st.subheader("Available balances", text_alignment="center")

            display_order = [
                "feeding",
                "internet",
                "transport",
                "emergency",
                "medical",
                "savings",
                "enjoyment",
                "debt_repayment"
            ]

            left_column, right_column = st.columns(2)

            for index, category in enumerate(display_order):
                values = allocations[category]

                if index % 2 == 0:
                    column = left_column
                else:
                    column = right_column

                with column:
                    with st.container(border=True):
                        st.markdown(
                            f"**{category.replace('_', ' ').title()}**"
                        )
                        st.write(
                            f"Available: ₦{values['current_balance']:,.2f}"
                        )

                        if values["daily_limit"] is not None:
                            st.caption(
                                f"Daily allocation: "
                                f"₦{values['daily_limit']:,.2f}"
                            )

            with st.form("spending_form"):
                category = st.selectbox(
                    "What did you spend money on?",
                    [
                        "feeding",
                        "internet",
                        "transport",
                        "emergency",
                        "medical",
                        "enjoyment"
                    ]
                )

                amount = st.number_input(
                    "Amount spent",
                    min_value=1.0,
                    step=100.0
                )

                description = st.text_input(
                    "Description (optional)"
                )

                submitted = st.form_submit_button(
                    "Record spending",
                    width="stretch"
                )

            if submitted:
                try:
                    result = record_spending(
                        budget_id=st.session_state["budget_id"],
                        category=category,
                        amount=amount,
                        description=description
                    )

                    message = (
                        f"₦{amount:,.2f} recorded for "
                        f"{result['category'].replace('_', ' ').title()}. "
                        f"Remaining balance: "
                        f"₦{result['current_balance']:,.2f}"
                    )

                    if result["daily_available"] is not None:
                        message += (
                            f". Available for feeding today: "
                            f"₦{result['daily_available']:,.2f}"
                        )

                    st.session_state["spending_message"] = message
                    st.rerun()

                except ValueError as error:
                    st.error(error)

        except ValueError as error:
            st.error(error)