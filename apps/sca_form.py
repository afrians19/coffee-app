import streamlit as st
import pandas as pd
import numpy as np
import json
import base64
import SessionState
import datetime
import os
import sys
import gspread
from google.oauth2.service_account import Credentials
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from security import (
    render_honeypot,
    is_bot_submission,
    check_submission_rate_limit,
    verify_and_guard_upload,
    sanitize_user_input,
    sanitize_dataframe_for_export,
)
from my_method import radar_chart, dataGsheet, notesGsheet, initDF, flavorWheel, render_flavor_wheel, render_coffee_data_card, sidebar_coffee_id_selector

speech_to_text = None

# data from gsheet <start>
scopes = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive.readonly'
]

credentials = Credentials.from_service_account_info(
    st.secrets["gcp_service_account"],
    scopes=scopes
)

gc = gspread.authorize(credentials)

sh = gc.open("Coffee Stock")

#select Stock
worksheet = sh.worksheet("Stock")

#select Dial-in SCA
worksheet_dialin = sh.worksheet("Dial-in SCA")

# data from gsheet <end>

flavor_df_list = 'FlavorWheelRaw.csv'


def mic_input_enabled():
    mic_toggle = os.getenv('ENABLE_MIC_INPUT')
    if mic_toggle is not None:
        return mic_toggle.lower() == 'true'
    return os.getenv('PORT') is None


def sidebar_voice_text_input(label, state_key, default_value=''):
    global speech_to_text
    input_key = f'{state_key}_input'
    mic_key = f'{state_key}_mic'
    handled_key = f'{state_key}_mic_handled'

    if input_key not in st.session_state:
        st.session_state[input_key] = default_value

    if mic_input_enabled() and speech_to_text is None:
        try:
            from streamlit_mic_recorder import speech_to_text
        except ImportError:
            pass

    if speech_to_text is None or not mic_input_enabled():
        st.sidebar.text_input(label, key=input_key)
        if speech_to_text is None:
            st.sidebar.caption('Mic unavailable: install `streamlit-mic-recorder` and restart the app.')
        else:
            st.sidebar.caption('Mic is disabled in this web deployment for stability.')
        return st.session_state[input_key]

    with st.sidebar:
        transcript = speech_to_text(
            language='en',
            start_prompt=f'🎤 {label}',
            stop_prompt=f'⏹️ {label}',
            just_once=True,
            use_container_width=True,
            key=mic_key,
        )

    if transcript and st.session_state.get(handled_key) != transcript:
        existing_text = st.session_state.get(input_key, '').strip()
        st.session_state[input_key] = (
            f'{existing_text} {transcript}'.strip() if existing_text else transcript
        )
        st.session_state[handled_key] = transcript

    st.sidebar.text_input(label, key=input_key)

    return st.session_state[input_key]

def app():
    st.write("""
    # Dial in - SCA form
    """)

    st.sidebar.header('Input Parameters')
    def user_input_features():
        id = sidebar_coffee_id_selector(worksheet, key_prefix='sca', default_id=1)
        dose_g = st.sidebar.number_input('Coffee weight (g)', 0.0, 100.0, 20.0)
        time_s = st.sidebar.number_input('Extraction time (s)', 0, 600, 120)
        yield_ml = st.sidebar.number_input('Yield (ml)', 0, 1000, 45)
        recipe = st.sidebar.slider('Recipe', 1, 1, 5)
        brew_method = st.sidebar.selectbox(
            'Select Brew Method', 
                (
                    'Pour Over', 'Aeropress', 'French Press', 'Tubruk', 'Hybrid Percolation Immersion', 'Cupping','No Bypass',
                    'Espresso', 'Espresso Modern', 'Espresso Turbo', 'Espresso Allonge', 'Espresso Londinium', 'Espresso Blooming', 
                    'Espresso Over (Sprover)', "Espresso Extractamundo Dos!", 'Espresso Milk', 'Espresso Adaptive (Medium)', 'SOUP', 
                    
                )
        )
        brew_tool = st.sidebar.selectbox(
            'Select Brew Tool', 
                (
                    'Espresso Machine', 'Nomad Espresso', 'Origami Plastic 01 - Conical', 'Origami Plastic 01 - Flat',
                    'V60 01 RAN','V60 01 Plastic', 'V60 01 Ceramic', 'V60 02 Plastic', 'V60 Glass 03', 
                    'V60 Switch', 'April Plastic', 'Pulsar', 'Mugen Switch','Mugen',
                    'Suji Wave', 'Mokapot','Vietnam Drip', 'Cupping Bowl',
                )
        )        
        roast_profile = st.sidebar.selectbox(
            'Select roast profile', 
                (
                    'Ultra-Light', 'Light', 
                    'Medium-Light','Medium', 'Medium-Dark', 'Dark',
                )
        )
        roasted_days = st.sidebar.number_input('roasted_days', 0,2000,14)
        temperature = st.sidebar.slider('Temperature', 80,100,93)
        fragrance_aroma = st.sidebar.slider('Fragrance/Aroma', 0.0,5.0,3.0)
        dry = st.sidebar.slider('Dry', 0,5,3)
        raw_qualities_dry = sidebar_voice_text_input('Qualities Dry', 'sca_qualities_dry')
        qualities_dry = sanitize_user_input(raw_qualities_dry, field_name='Qualities Dry', max_length=500)
        break_ = st.sidebar.slider('Break', 0,5,3)
        raw_qualities_break = sidebar_voice_text_input('Qualities Break', 'sca_qualities_break')
        qualities_break = sanitize_user_input(raw_qualities_break, field_name='Qualities Break', max_length=500)
        flavor = st.sidebar.slider('Flavor', 0.0,5.0,3.0)
        raw_notes = sidebar_voice_text_input('Notes', 'sca_notes')
        notes = sanitize_user_input(raw_notes, field_name='Notes', max_length=500)
        aftertaste = st.sidebar.slider('Aftertaste', 0.0,5.0,3.0)
        acidity = st.sidebar.slider('Acidity', 0.0,5.0,3.0)
        acidity_intensity = st.sidebar.slider('Acidity Intensity', 0,5,3)
        body = st.sidebar.slider('Body', 0.0,5.0,3.0)
        body_level = st.sidebar.slider('Body Level', 0,5,3)
        uniformity = st.sidebar.slider('Uniformity', 0,5,3)
        balance = st.sidebar.slider('Balance', 0.0,5.0,3.0)
        clean_cup = st.sidebar.slider('Clean cup', 0,5,3)
        sweetness = st.sidebar.slider('Sweetness', 0,5,3)
        rating = st.sidebar.slider('Rating', 0.0,5.0,3.0)
        raw_notes_recipe = sidebar_voice_text_input('Recipe Notes', 'sca_notes_recipe')
        notes_recipe = sanitize_user_input(raw_notes_recipe, field_name='Recipe Notes', max_length=500)
        grinder = st.sidebar.selectbox(
            'Select Grinder', 
                (                     
                    'DF64 SSP LS', 'FGM600AD SSP MP', 'C40', 'FGM AF74', 'GR 74'
                )
        )
        grinder_setting = st.sidebar.number_input('Grinder Setting', 0,200,72)
        date_time = datetime.datetime.now()

        data = {'id': id,
                'dose_g': dose_g,
                'time_s': time_s,
                'yield_ml': yield_ml,
                'recipe': recipe,
                'roast_profile': roast_profile,
                'roasted_days': roasted_days,
                'temperature': temperature,
                'fragrance_aroma': fragrance_aroma,
                'dry': dry,
                'qualities_dry': qualities_dry,                 
                'break': break_,
                'qualities_break': qualities_break,
                'flavor': flavor,
                'aftertaste': aftertaste,
                'acidity': acidity,
                'acidity_intensity': acidity_intensity,
                'body': body,
                'body_level': body_level,
                'uniformity': uniformity,
                'balance': balance,
                'clean_cup': clean_cup,
                'sweetness': sweetness,
                'rating': rating,
                'notes': notes,
                'notes_recipe': notes_recipe,
                'grinder': grinder,
                'grinder_setting': grinder_setting,
                'date_time': date_time,
                'brew_method': brew_method, 
                'brew_tool': brew_tool,
                }
        features = pd.DataFrame(data, index=[0])
        return features

    #user input data
    st.sidebar.markdown('''
    ---
    Created with ❤️ by [Airkopi Café](https://lynk.id/airkopi/).
    ''')    

    # User input data
    df = user_input_features()
    if st.button("Display Your Input"):
        st.write(df)
    
    #ghseet data
    df_gsheet = dataGsheet(worksheet, df)
    if df_gsheet.empty:
        st.warning(f"Coffee ID {df['id'].iloc[0]} was not found in Stock. Please select a valid Coffee ID.")
        return
    render_coffee_data_card(df_gsheet)

    flavorNotes = notesGsheet(df_gsheet)
    input_df = initDF(flavorNotes, flavor_df_list)
    render_flavor_wheel(input_df)

    categories = ['Aroma', 'Flavor', 'Aftertaste', 'Acidity', 'Body', 'Uniformity', 
                'Balance', 'Clean Cup', 'Sweetness']
    categories = [*categories, categories[0]]

    score1 = [df.fragrance_aroma[0], df.flavor[0], df.aftertaste[0], df.acidity[0], df.body[0], df.uniformity[0],
            df.balance[0], df.clean_cup[0], df.sweetness[0]]

    score1 = [*score1, score1[0]]
    coffee_name = df_gsheet['Coffee'].iloc[0]

    radar_chart(score1, categories, coffee_name)
    st.write('Tasting notes: ', df['notes'].iloc[0])

    # Create input dataframe
    data = df

    # persist state of dataframe (initialize with empty DataFrame so row 0 isn't seeded with dummy data)
    session_state = SessionState.get(df=pd.DataFrame())

    # Bot Honeypot Trap
    render_honeypot("sca")

    if st.button("Spreadsheet Upload SCA"):
        allowed, msg = verify_and_guard_upload(
            form_id="sca",
            worksheet=worksheet_dialin,
            session_action="sca_upload",
            cooldown_seconds=4.0,
            max_session_per_minute=10,
            max_sheet_rows=50_000
        )
        if not allowed:
            st.warning(msg)
        else:
            upload_df = session_state.df if not session_state.df.empty else df
            upload_df = upload_df.copy()
            upload_df['date_time'] = upload_df['date_time'].astype(str)
            # Formula injection sanitization
            clean_upload_df = sanitize_dataframe_for_export(upload_df)
            dial_in_data = json.loads(
                json.dumps(
                    clean_upload_df.values.tolist(),
                    default=lambda o: int(o) if isinstance(o, np.integer) else float(o) if isinstance(o, np.floating) else str(o)
                )
            )
            try:
                worksheet_dialin.append_rows(dial_in_data, table_range='A1')
                st.success(f'SCA form has been uploaded ({len(dial_in_data)} row(s))!')
            except Exception as exc:
                st.error(f'Upload failed: {exc}')

    if st.button("Add new value"):
        # update dataframe state
        session_state.df = pd.concat([session_state.df, data], ignore_index=True)
        st.text("Updated dataframe")
        st.dataframe(session_state.df)

    download = st.button('Download data (.csv)')
    if download:
        if not session_state.df.empty:
            clean_df = sanitize_dataframe_for_export(session_state.df)
            csv = clean_df.to_csv(index=False)
            b64 = base64.b64encode(csv.encode()).decode()
            linko = f'<a href="data:file/csv;base64,{b64}" download="sca_form.csv">Download csv file</a>'
            st.markdown(linko, unsafe_allow_html=True)
        else:
            st.warning("No data to download yet. Please add a new value first.")
