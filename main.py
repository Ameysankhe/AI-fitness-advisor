import streamlit as st
from ai import ask_ai, get_macros
from profiles import create_profile, get_notes, get_profile
from form_submit import update_personal_info, add_note, delete_note

st.title("Personal Fitness Tool")
st.set_page_config(page_title="Fit AI", page_icon="./assets/icon.png")


@st.fragment()
def personal_data_form():
    with st.form("personal_data"):
        st.header("Personal Data")

        profile = st.session_state.profile

        name = st.text_input("Name", value=profile["general"]["name"])

        age = st.number_input("Age", min_value=1, max_value=120, step=1, value=profile["general"]["age"])

        weight = st.number_input("Weight (kg)", min_value=10.0, max_value=300.0, step=0.1, value=float(profile["general"]["weight"]))

        height = st.number_input("Height (cm)", min_value=100.0, max_value=250.0, step=0.1, value=float(profile["general"]["height"]))

        genders = ["Male", "Female", "Other"]
        gender = st.radio("Gender", genders, genders.index(profile["general"].get("gender", "Male")))

        activities = (
            "Sedentary",
            "Lightly Active",
            "Moderately Active",
            "Very Active",
            "Super Active",
        )
        activity_level = st.selectbox("Activity Level",activities, index=activities.index(
                profile["general"].get("activity_level", "Sedentary")
            ))

        personal_data_submit = st.form_submit_button("Save")
        if personal_data_submit:
            if all([name, age, weight, height, gender, activity_level]):
                with st.spinner():
                    st.session_state.profile = update_personal_info(
                        profile,
                        "general",
                        name=name,
                        weight=weight,
                        height=height,
                        gender=gender,
                        age=age,
                        activity_level=activity_level,
                    ) 
                    st.success("Information saved.")
            else:
                st.warning("Please fill in all of the data!")

@st.fragment()
def goals_form():
    profile = st.session_state.profile
    with st.form("goals_form"):
        st.header("Goals")
        goals = st.multiselect(
            "Select your Goals",
            ["Muscle Gain", "Fat Loss", "Stay Active"],
            default=profile.get("goals", ["Muscle Gain"]),
        )

        goals_submit = st.form_submit_button("Save")
        if goals_submit:
            if goals:
                with st.spinner():
                    st.session_state.profile = update_personal_info(
                        profile, "goals", goals=goals
                    )
                    st.success("Goals updated")
            else:
                st.warning("Please select at least one goal.")

# @st.fragment()
# def macros():
#     profile = st.session_state.profile
#     nutrition = st.container(border=True)
#     nutrition.header("Macros")
#     if nutrition.button("Generate with AI"):
#         result = get_macros(profile.get("general"), profile.get("goals"))
#         profile["nutrition"] = result
#         nutrition.success("AI has generated the results.")

#     with nutrition.form("nutrition_form", border=False):
#         col1, col2, col3, col4 = st.columns(4)
#         with col1:
#             calories = st.number_input(
#                 "Calories",
#                 min_value=0,
#                 step=1,
#                 value=profile["nutrition"].get("calories", 0),
#             )
#         with col2:
#             protein = st.number_input(
#                 "Protein",
#                 min_value=0,
#                 step=1,
#                 value=profile["nutrition"].get("protein", 0),
#             )
#         with col3:
#             fat = st.number_input(
#                 "Fat",
#                 min_value=0,
#                 step=1,
#                 value=profile["nutrition"].get("fat", 0),
#             )
#         with col4:
#             carbs = st.number_input(
#                 "Carbs",
#                 min_value=0,
#                 step=1,
#                 value=profile["nutrition"].get("carbs", 0),
#             )

#         if st.form_submit_button("Save"):
#             with st.spinner():
#                 st.session_state.profile = update_personal_info(
#                     profile,
#                     "nutrition",
#                     protein=protein,
#                     calories=calories,
#                     fat=fat,
#                     carbs=carbs,
#                 )
#                 st.success("Information saved")
#                 st.rerun()

@st.fragment()
def macros():
    
    profile = st.session_state.profile

    # Initialize temporary buffer (always safe)
    if "macros_buffer" not in st.session_state:
        st.session_state.macros_buffer = profile.get("nutrition", {}).copy()

    # Container
    nutrition = st.container(border=True)
    nutrition.header("Macros")

    # --- Generate with AI (NO rerun needed) ---
    if nutrition.button("Generate with AI"):
        ai_macros = get_macros(profile.get("general"), profile.get("goals"))
        if ai_macros:
            st.session_state.macros_buffer = ai_macros.copy()   # update temp buffer only
            st.success("AI has generated new macros.")

    # --- Form ---
    with nutrition.form("nutrition_form", border=False):
        buf = st.session_state.macros_buffer

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            calories = st.number_input(
                "Calories", min_value=0, step=1,
                value=buf.get("calories", 0)
            )

        with col2:
            protein = st.number_input(
                "Protein", min_value=0, step=1,
                value=buf.get("protein", 0)
            )

        with col3:
            fat = st.number_input(
                "Fat", min_value=0, step=1,
                value=buf.get("fat", 0)
            )

        with col4:
            carbs = st.number_input(
                "Carbs", min_value=0, step=1,
                value=buf.get("carbs", 0)
            )

        # --- Save (NO rerun required!) ---
        if st.form_submit_button("Save"):

            # Update both the buffer & actual profile
            updated = {
                "calories": calories,
                "protein": protein,
                "fat": fat,
                "carbs": carbs,
            }

            st.session_state.macros_buffer = updated.copy()
            st.session_state.profile = update_personal_info(
                profile, "nutrition", **updated
            )

            st.success("Macros saved successfully.")



# @st.fragment()
# def notes():
#     st.subheader("Notes: ")
#     for i, note in enumerate(st.session_state.notes):
#         cols = st.columns([5, 1])
#         with cols[0]:
#             st.text(note.get("text"))
#         with cols[1]:
#             if st.button("Delete", key=i):
#                 delete_note(note.get("_id"))
#                 st.session_state.notes.pop(i)
#                 st.rerun()
    
#     new_note = st.text_input("Add a new note: ")
#     if st.button("Add Note"):
#         if new_note:
#             note = add_note(new_note, st.session_state.profile_id)
#             st.session_state.notes.append(note)

@st.fragment()
def notes():
    st.subheader("Notes: ")

    # --- render existing notes ---
    for i, note in enumerate(st.session_state.notes):
        cols = st.columns([5, 1])
        with cols[0]:
            st.text(note.get("text"))
        with cols[1]:
            if st.button("Delete", key=f"del_{i}"):
                delete_note(note.get("_id"))
                st.session_state.notes.pop(i)
                st.rerun()

    # --- FIRST: Handle note submission BEFORE widget is created ---
    if "add_note_triggered" in st.session_state and st.session_state.add_note_triggered:
        text = st.session_state.note_input.strip()
        if text:
            note = add_note(text, st.session_state.profile_id)
            st.session_state.notes.append(note)

        # RESET THE INPUT SAFELY BEFORE WIDGET CREATION
        st.session_state.note_input = ""
        st.session_state.add_note_triggered = False

        st.rerun()   # safe rerun

    # --- text input WITH KEY ---
    new_note = st.text_input("Add a new note:", key="note_input")

    # --- Add button ---
    if st.button("Add Note"):
        st.session_state.add_note_triggered = True
        st.rerun()

@st.fragment()
def ask_ai_func():
    st.subheader("Ask AI")
    user_question = st.text_input("Ask AI a question: ")
    if st.button("Ask AI"):
        with st.spinner():
            result = ask_ai(user_question, st.session_state.profile)
            st.write(result)

def forms():
    if "profile" not in st.session_state:
        profile_id = 1
        profile = get_profile(profile_id)
        if not profile:
            profile_id, profile = create_profile(profile_id)
        
        st.session_state.profile = profile
        st.session_state.profile_id = profile_id
    
    if "notes" not in st.session_state:
        st.session_state.notes = get_notes(st.session_state.profile_id)
    personal_data_form()
    goals_form()
    macros()
    notes()
    ask_ai_func()

if __name__ == "__main__":
    forms()
