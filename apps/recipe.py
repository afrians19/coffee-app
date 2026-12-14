import html
import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
import plotly.express as px
import plotly.graph_objects as go
import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from security import sanitize_dataframe_for_export, sanitize_user_input
from my_method import sidebar_coffee_id_selector, render_tasting_notes_pills, render_coffee_data_card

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

#select Dial-in Basic 
worksheet_dialin = sh.worksheet("Dial-in Basic")

# data from gsheet <end>

#full tasting notes database
flavor_df_list = 'FlavorWheelRaw.csv'

DENSITY_REFERENCE_ITEMS = [
    (350, 4), (360, 26), (370, 27), (380, 3), (390, 8),
    (400, 9), (410, 20), (430, 38), (450, 53), (500, 56),
]


@st.cache_data(ttl=300, show_spinner=False)
def _fetch_dialin_records(_worksheet, sheet_key):
    """Fetch and cache Dial-in Basic records from Google Sheets."""
    return pd.DataFrame(_worksheet.get_all_records())


def _render_brew_summary_cards(density, temp_brew, grinder_setting, dose, strength, coffee_water_ratio):
    """Render the 3-column horizontal metric summary cards for brew parameters."""
    dose_str = f"{float(dose):g}"
    df64_val = int(grinder_setting / 13.5)
    c40_val = int(grinder_setting / 30)
    micron_val = int(grinder_setting)

    flame_svg = (
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" '
        'stroke="#B45309" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 '
        '.5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>'
        '</svg>'
    )
    sliders_svg = (
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" '
        'stroke="#B45309" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/>'
        '<line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/>'
        '<line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/>'
        '<line x1="1" y1="14" x2="7" y2="14"/><line x1="9" y1="8" x2="15" y2="8"/>'
        '<line x1="17" y1="16" x2="23" y2="16"/>'
        '</svg>'
    )
    scale_svg = (
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" '
        'stroke="#B45309" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/>'
        '<path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/>'
        '<path d="M7 21h10"/><path d="M12 3v18"/>'
        '<path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/>'
        '</svg>'
    )

    cards = [
        (flame_svg, "Density &amp; Suggested Temp", f"{int(density)} g/L &middot; {temp_brew}&deg;C"),
        (sliders_svg, f"Grinder Conversion ({micron_val} &micro;m)", f"DF64: {df64_val} &middot; C40: {c40_val} Clicks"),
        (scale_svg, f"Coffee to Water Ratio ({html.escape(str(strength))})", f"{dose_str} g : {coffee_water_ratio} ml"),
    ]

    cards_html = []
    for icon_svg, label_html, value_html in cards:
        cards_html.append(
            '<div class="coffee-card" style="padding:18px 20px; margin-bottom:0; '
            'display:flex; align-items:center; gap:16px;">'
            '<div style="width:48px; height:48px; border-radius:12px; background-color:#FEF3C7; '
            'display:flex; align-items:center; justify-content:center; flex-shrink:0;">'
            f'{icon_svg}</div>'
            '<div style="min-width:0;">'
            f'<div style="font-size:0.84rem; color:#6B5B4D; font-weight:500; margin-bottom:4px;">{label_html}</div>'
            f'<div style="font-size:1.22rem; color:#2D2219; font-weight:700; line-height:1.25;">{value_html}</div>'
            '</div>'
            '</div>'
        )

    st.markdown(
        '<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(240px, 1fr)); '
        'gap:16px; margin-top:6px; margin-bottom:22px;">'
        + ''.join(cards_html)
        + '</div>',
        unsafe_allow_html=True,
    )


def _render_density_reference_grid():
    """Render the Density Reference ID items as a responsive 5-column card grid."""
    items_html = []
    for density_val, ref_id in DENSITY_REFERENCE_ITEMS:
        items_html.append(
            '<div style="background-color:#FAF7F2; border:1px solid #E6DCD0; '
            'border-radius:12px; padding:10px 14px;">'
            f'<div style="font-size:0.92rem; color:#2D2219; font-weight:700; margin-bottom:2px;">Density {density_val}</div>'
            f'<div style="font-size:0.82rem; color:#6B5B4D; font-weight:500;">ID {ref_id}</div>'
            '</div>'
        )

    st.markdown(
        '<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(145px, 1fr)); gap:10px;">'
        + ''.join(items_html)
        + '</div>',
        unsafe_allow_html=True,
    )


def _render_recipe_metric_grid(title, items, subtitle=None):
    """Render a clean key-value metric grid for Auto Recipe outputs."""
    cards_html = []
    for label, value in items:
        cards_html.append(
            '<div style="background-color:#FAF7F2; border:1px solid #E6DCD0; '
            'border-radius:12px; padding:11px 14px;">'
            f'<div style="font-size:0.8rem; color:#6B5B4D; font-weight:500; margin-bottom:3px;">{html.escape(str(label))}</div>'
            f'<div style="font-size:1.05rem; color:#2D2219; font-weight:700;">{html.escape(str(value))}</div>'
            '</div>'
        )

    subtitle_html = (
        f'<div style="font-size:0.9rem; color:#6B5B4D; margin-bottom:12px;">{html.escape(subtitle)}</div>'
        if subtitle
        else ''
    )

    st.markdown(
        '<div style="margin-top:14px; padding-top:14px; border-top:1px solid #EFE7DC;">'
        f'<div style="font-size:1rem; font-weight:700; color:#2D2219; margin-bottom:6px;">{html.escape(title)}</div>'
        f'{subtitle_html}'
        '<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(150px, 1fr)); gap:10px;">'
        + ''.join(cards_html)
        + '</div>'
        '</div>',
        unsafe_allow_html=True,
    )


def _render_recipe_guide_card(title, steps, note=None):
    """Render a clean step-by-step recipe card for Recipe Guide selections."""
    steps_html = ''.join(
        f'<li style="margin-bottom:6px; color:#2D2219;"><strong>{html.escape(step_label)}:</strong> {html.escape(step_detail)}</li>'
        for step_label, step_detail in steps
    )
    note_html = (
        f'<div style="margin-top:10px; font-size:0.86rem; color:#6B5B4D;">{html.escape(note)}</div>'
        if note
        else ''
    )
    st.markdown(
        '<div style="margin-top:14px; background-color:#FAF7F2; border:1px solid #E6DCD0; '
        'border-radius:12px; padding:16px 18px;">'
        f'<div style="font-size:1.02rem; font-weight:700; color:#2D2219; margin-bottom:10px;">{html.escape(title)}</div>'
        f'<ul style="margin:0; padding-left:18px; line-height:1.6;">{steps_html}</ul>'
        f'{note_html}'
        '</div>',
        unsafe_allow_html=True,
    )

def app():
    st.write("""
    # Brewing Guide
    """)

    st.sidebar.header('Input Parameters')
    radar_metrics = ['fragrance_aroma', 'acidity', 'sweetness', 'flavor', 'aftertaste']
    radar_labels = ['Aroma', 'Acidity', 'Sweetness', 'Flavor', 'After Taste']
    parallel_dimensions = [
        'dose_g', 'yield_ml', 'time_s', 'temperature', 'grinder_setting',
        'fragrance_aroma', 'acidity', 'sweetness', 'flavor', 'aftertaste', 'rating',
    ]
    
    def user_input_features():
        id = sidebar_coffee_id_selector(worksheet, key_prefix='recipe', default_id=1)
        grinder_micron = st.sidebar.number_input('Micron to Grinder', 0, 2000, 720)
        dose = st.sidebar.number_input('Dose', 0.0, 1000.0, 12.0)
        strength = st.sidebar.selectbox(
            'Select Coffee Strength ', 
                (
                    '60g/L 16.67', '65g/L 15.4', '70g/L 14.3',
                    '75g/L 13.3', '80g/L 12.5', '100g/L 10'
                )
        )
        taste_profile = st.sidebar.selectbox(
            'Select Taste Profile ', 
                (
                    'Sweetness', 'Acidity', 'Balanced', 'Iced', 'Clarity'
                )
        )        
        
        data = {'id': id,
                'grinder_micron': grinder_micron,
                'strength': strength,
                'dose': dose,
                'taste_profile': taste_profile,
                }
        features = pd.DataFrame(data, index=[0])
        return features

    def dataGsheet(worksheet, df):
        df_gsheet = pd.DataFrame(worksheet.get_all_records())
        df_gsheet = df_gsheet.astype(str)
        df_gsheet = df_gsheet[[
            'id', 'Coffee','Notes', 'Height', 'Process', 'Location', 'Density','Age (rdtotoday)', 'Age (rdtofreeze)',
            ]]

        #select row based on id 
        values_list = df_gsheet.loc[df_gsheet['id'] == str(df['id'].iloc[0])]
        return values_list

    def dataGsheet2Filter(worksheet2, df):
        sheet_id = getattr(getattr(worksheet2, 'spreadsheet', None), 'id', 'default')
        sheet_title = getattr(worksheet2, 'title', 'Dial-in Basic')
        df_gsheet = _fetch_dialin_records(worksheet2, f'{sheet_id}:{sheet_title}').copy()
        df_gsheet = df_gsheet.astype(str)
        numeric_columns = [
            'rating', 'dose_g', 'yield_ml', 'time_s', 'temperature',
            'fragrance_aroma', 'aftertaste', 'acidity', 'sweetness', 'flavor', 'mouthfeel',
        ]
        df_gsheet[numeric_columns] = df_gsheet[numeric_columns].apply(
            pd.to_numeric, errors='coerce'
        )
        df_gsheet = df_gsheet[[
            'id', 'rating', 'grinder', 'grinder_setting', 'dose_g',
            'yield_ml', 'time_s','temperature',
            'brew_method', 'brew_tool', 'notes_recipe', 'notes','fragrance_aroma',
            'aftertaste', 'acidity', 'sweetness', 'flavor', 'mouthfeel',
            ]]

        #select row based on id 
        # values_list = df_gsheet.loc[df_gsheet['id'] == str(df['id'].iloc[0])]
        df_gsheet["ratio"] = df_gsheet["yield_ml"] / df_gsheet["dose_g"]
        df_id = str(df['id'].iloc[0])
        values_list = df_gsheet.query("id == @df_id").sort_values(by='rating', ascending=False)
        value_list_filter = values_list[values_list['brew_method'].str.contains("Pour|Hybrid", na=False)]
        return value_list_filter

    def dataGsheet2Spro(worksheet2, df):
        sheet_id = getattr(getattr(worksheet2, 'spreadsheet', None), 'id', 'default')
        sheet_title = getattr(worksheet2, 'title', 'Dial-in Basic')
        df_gsheet = _fetch_dialin_records(worksheet2, f'{sheet_id}:{sheet_title}').copy()
        df_gsheet = df_gsheet.astype(str)
        numeric_columns = [
            'rating', 'dose_g', 'yield_ml', 'time_s', 'temperature',
            'fragrance_aroma', 'aftertaste', 'acidity', 'sweetness', 'flavor', 'mouthfeel',
        ]
        df_gsheet[numeric_columns] = df_gsheet[numeric_columns].apply(
            pd.to_numeric, errors='coerce'
        )

        df_gsheet = df_gsheet[[
            'id', 'rating', 'grinder', 'grinder_setting', 'dose_g',
            'yield_ml', 'time_s', 
            'temperature', 'brew_method', 'notes_recipe','notes','fragrance_aroma',
            'aftertaste', 'acidity', 'sweetness', 'flavor', 'mouthfeel',
            ]]

        #select row based on id 
        # values_list = df_gsheet.loc[df_gsheet['id'] == str(df['id'].iloc[0])]
        df_id = str(df['id'].iloc[0])
        values_list = df_gsheet.query("id == @df_id").sort_values(by='rating', ascending=False)
        value_list_spro = values_list[values_list['brew_method'].str.contains("Espresso")]

        # For SSP MP / LS grinder only
        # value_list_MP = values_list[values_list['grinder'].str.contains("MP|LS", na=False)]
        # value_list_spro = value_list_MP[value_list_MP['brew_method'].str.contains("Espresso")]
        
        return value_list_spro

    def apply_numeric_operator_filter(df_filter, column_name, operator, value):
        if operator == '>':
            return df_filter[df_filter[column_name] > value]
        if operator == '<':
            return df_filter[df_filter[column_name] < value]
        if operator == '>=':
            return df_filter[df_filter[column_name] >= value]
        if operator == '<=':
            return df_filter[df_filter[column_name] <= value]
        if operator == '==':
            return df_filter[df_filter[column_name] == value]
        if operator == '!=':
            return df_filter[df_filter[column_name] != value]
        return df_filter

    def apply_contains_text_filter(df_filter, column_name, search_text):
        if not search_text:
            return df_filter
        return df_filter[
            df_filter[column_name].astype(str).str.contains(
                search_text, na=False, case=False
            )
        ]

    def notesGsheet(df_gsheet):
        values_list_notes = df_gsheet['Notes']
        values_list_notes = [x for xs in values_list_notes for x in xs.split(',')]
        values_list_notes = [x.strip(' ') for x in values_list_notes]
        
        return values_list_notes

    def initDF(notes, flavorWheelList):
        flavor_df_list = pd.read_csv(flavorWheelList)
        flavor_df_list = flavor_df_list.reset_index()  # make sure indexes pair with number of rows
        header = [{'Parent':10, 'Child':100, 'Grandchild': 1000}]
        input_df = pd.DataFrame(header)
        input_df.drop(input_df.index, inplace=True)
        for index, row in flavor_df_list.iterrows():
            for i in notes:
                if i == row['Grandchild']:
                    input_data = {'Parent':[row['Parent']], 'Child':[row['Child']], 'Grandchild': [i]}
                    notes_df = pd.DataFrame(input_data)
                    input_df = pd.concat((input_df, notes_df), ignore_index=True)
        return input_df

    def flavorWheel(input_df):
        flavor_palette = {
            'Floral': '#7C3AED',
            'Fruity': '#2563EB',
            'Green/vegetative': '#2F855A',
            'Nutty/Cocoa': '#92400E',
            'Other': '#475569',
            'Roasted': '#9A3412',
            'Sour': '#D97706',
            'Spices': '#B91C1C',
            'Sweet': '#DB2777',
        }
        fig = px.sunburst(
            input_df,
            path=['Parent', 'Child', 'Grandchild'],
            color='Parent',
            color_discrete_map=flavor_palette,
        )
        fig.update_traces(
            textfont=dict(color='#FFF7ED', size=16),
            insidetextorientation='auto',
            hovertemplate='<b>%{label}</b><br>Group: %{parent}<extra></extra>',
            marker=dict(line=dict(color='#F5E6D3', width=1.2)),
        )
        fig.update_layout(
            autosize=True,
            height=520,
            template='plotly_white',
            paper_bgcolor='#FFF9F0',
            plot_bgcolor='#FFF9F0',
            margin=dict(t=70, l=10, r=10, b=10),
            title={
                'text': "Coffee Tasting Notes",
                'y':0.95,
                'x':0.5,
                'xanchor': 'center',
                'yanchor': 'top'
                },
            font=dict(
                family="eczar semibold",
                size=18,
                color='#2B2118',
                ),
            hoverlabel=dict(
                bgcolor='#FFFDF8',
                font=dict(color='#2B2118', size=14),
            ),
            uniformtext=dict(
                minsize=10,
                mode='hide',
            ),
            )
        return fig

    def recipe_radar_chart(selected_df, chart_title):
        fig = go.Figure()
        color_cycle = px.colors.qualitative.Bold

        for position, (row_index, selected_row) in enumerate(selected_df.iterrows()):
            score_values = [selected_row.get(column, 0) for column in radar_metrics]
            score_values = [value if pd.notna(value) else 0 for value in score_values]
            closed_scores = score_values + [score_values[0]]
            closed_labels = radar_labels + [radar_labels[0]]
            line_color = color_cycle[position % len(color_cycle)]
            trace_name = (
                f"idx {row_index} | id {selected_row.get('id', '')} | "
                f"rating {selected_row.get('rating', '')}"
            )

            fig.add_trace(
                go.Scatterpolar(
                    r=closed_scores,
                    theta=closed_labels,
                    fill='toself',
                    mode='lines+markers',
                    line=dict(color=line_color, width=3),
                    marker=dict(size=7, color=line_color, line=dict(color='#FFF7ED', width=1.2)),
                    fillcolor=line_color,
                    opacity=0.28,
                    hovertemplate='%{theta}: %{r}<extra>' + trace_name + '</extra>',
                    name=trace_name,
                )
            )
        
        fig.update_layout(
            title=dict(
                text=chart_title,
                x=0.5,
                xanchor='center',
                font=dict(size=24, color='#2B2118'),
            ),
            template='plotly_white',
            paper_bgcolor='#FFF9F0',
            plot_bgcolor='#FFF9F0',
            margin=dict(t=80, l=40, r=40, b=40),
            height=520,
            showlegend=True,
            legend=dict(
                orientation='h',
                yanchor='bottom',
                y=1.08,
                xanchor='center',
                x=0.5,
            ),
            polar=dict(
                bgcolor='#FFF9F0',
                radialaxis=dict(
                    range=[0, 5],
                    tickvals=[1, 2, 3, 4, 5],
                    tickfont=dict(size=12, color='#6B5B4D'),
                    gridcolor='#E8D9C8',
                    gridwidth=1,
                    linecolor='#D8C3A5',
                    angle=90,
                ),
                angularaxis=dict(
                    tickfont=dict(size=16, color='#2B2118'),
                    gridcolor='#E8D9C8',
                    linecolor='#D8C3A5',
                    direction='clockwise',
                    rotation=90,
                ),
            ),
            hoverlabel=dict(
                bgcolor='#FFFDF8',
                font=dict(color='#2B2118', size=14),
            ),
        )
        st.plotly_chart(fig, theme=None, use_container_width=True)

    def render_selected_recipe_dialin_visual(selected_df, chart_title_prefix):
        if selected_df.empty:
            st.info('no selected data to show')
            return

        # chart_title = f'{chart_title_prefix} Comparison'
        chart_title = ''
        recipe_radar_chart(selected_df, chart_title)

    def render_recipe_dialin_selector(history_df, selector_key, chart_title_prefix):
        if history_df.empty:
            st.info('no selected data to show')
            return

        selectable_df = history_df.copy()
        display_columns = [
            'rating', 'grinder', 'grinder_setting', 'dose_g',
            'yield_ml', 'time_s', 'temperature', 'brew_method', 'brew_tool',
            'notes_recipe', 'notes', 'fragrance_aroma', 'aftertaste',
            'acidity', 'sweetness', 'flavor',
        ]
        display_columns = [column for column in display_columns if column in selectable_df.columns]

        try:
            st.dataframe(selectable_df[display_columns], use_container_width=True)
        except TypeError:
            st.dataframe(selectable_df[display_columns])

        selected_index = st.multiselect(
            'Select index rows',
            options=selectable_df.index.tolist(),
            format_func=lambda idx: f'Index {idx}',
            key=f'{selector_key}_dialin_multiselect',
        )

        if not selected_index:
            st.info('no selected data to show')
            return

        selected_full_df = history_df.loc[selected_index].copy()
        clean_selected_df = sanitize_dataframe_for_export(selected_full_df)
        csv_data = clean_selected_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label='Download selected data (.csv)',
            data=csv_data,
            file_name=f'{selector_key}_selected_data.csv',
            mime='text/csv',
            key=f'{selector_key}_download_selected_csv',
        )

        render_selected_recipe_dialin_visual(selected_full_df, chart_title_prefix)

    def DensityToTemp (density):
        if density >= 350 and density <360:
            temp = 90

        if density >= 360 and density <380:
            temp = 91
        
        if density >= 380 and density <400:
            temp = 92

        if density >= 400 and density <420:
            temp = 93

        if density >= 420 and density <430:
            temp = 94

        if density >= 430 and density <450:
            temp = 95
        
        if density >= 450:
            temp = 96
        
        return temp
    
    def DensityCompass(density, dose, process, height):

        if density <360:
            temp = 88
            bar = 6
            Yield = 1.5 * dose
            milk = (dose*15.4*0.85) - (Yield)
            if dose >=14 and dose <19:
                grinder = 12            
            elif dose >=19 and dose <24:
                grinder = 15
            elif dose <14:
                grinder = 10
            else:
                grinder = 16           

        if density >= 360 and density <390:
            temp = 91
            bar = 7
            Yield = 2 * dose
            milk = (dose*16*0.85) - (Yield)
            if dose >=14 and dose <19:
                grinder = 11
            elif dose >=19 and dose <24:
                grinder = 13
            elif dose <14:
                grinder = 9
            else:
                grinder = 14

        if density >= 390 and density <430:
            temp = 93
            bar = 8
            Yield = 2.5 * dose
            milk = (dose*16.67*0.85) - (Yield)
            
            if dose >=14 and dose <19:
                grinder = 10
            elif dose >=19 and dose <24:
                grinder = 12
            elif dose <14:
                grinder = 8
            else:
                grinder = 13
        if density >= 430:
            temp = 95
            bar = 9
            Yield = 3 * dose
            milk = (dose*17*0.85) - (Yield)
            if dose >=14 and dose <19:
                grinder = 9
            elif dose >=19 and dose <24:
                grinder = 10
            elif dose <14:
                grinder = 7
            else:
                grinder = 11
        
        if height>1900:
            return temp, bar-1, grinder+2, Yield, milk

        if 'ash' in process:
            return temp+1, bar+1, grinder-2, Yield, milk
        
        if 'tural' in process:
            return temp-1, bar-1, grinder+2, Yield, milk
        
        return temp, bar, grinder, Yield, milk
    
    def DensityFilter(density, dose, taste_profile, process, height):

        if dose <=15:
            grinder = 53            
        elif dose >15 and dose <=20:
            grinder = 59
        elif dose >20 and dose <=30:
            grinder = 62                
        else:
            grinder = 70

        if density >=350 and density <=380:
            ratio = 14.3
            temp = 88
            grinder = grinder + 5
        elif density >=381 and density <=420:
            ratio = 15.4
            temp = 92
        elif density >420:
            ratio = 16.67
            temp = 95
            grinder = grinder - 5

        if taste_profile == 'Sweetness':
            dripper = 'Flat'
            recipe = 'Hoffman'
            grinder = grinder + 6            
        elif taste_profile == 'Acidity':
            dripper = 'Conical'
            recipe = 'Tetsu'
            grinder = grinder + 20
            ratio = ratio - 1 
        elif taste_profile == 'Balanced': 
            dripper = 'Conical'
            recipe = '5 pour'
            grinder = grinder
        elif taste_profile == 'Clarity': 
            dripper = 'Puck'
            recipe = '1-2-1 Gabi'
            grinder = grinder - 10    
        else:
            dripper = 'Conical'
            recipe = 'Iced'
            grinder = grinder - 5
            ratio = ratio - 1 

        # for decaf
        if 'Process' in process:
            return temp, ratio, grinder-8, dripper, recipe
        
        if height>1900:
            return temp, ratio, grinder+5, dripper, recipe
        
        return temp, ratio, grinder, dripper, recipe
        
    # def CoffeeProcessCheck(process):
    #     if "tural" in process:
    #         st.write("Process:", process, " - Careful! Prone to overextract ( 3 pour <93C )")

    def CoffeeWaterRatio(strength, dose):

        if strength == '60g/L 16.67':
            water = dose * 16.67
             
        if strength == '65g/L 15.4':
            water = dose * 15.4

        if strength == '70g/L 14.3':
            water = dose * 14.3

        if strength == '75g/L 13.3':
            water = dose * 13.3

        if strength == '80g/L 12.5':
            water = dose * 12.5

        if strength == '100g/L 10':
            water = dose * 10

        return int(water)

    df = user_input_features()
    
    #ghseet data
    st.sidebar.markdown('''
    ---
    Created with ❤️ by [Airkopi Café](https://lynk.id/airkopi/).
    ''')      
    df_gsheet = dataGsheet(worksheet, df)
    if df_gsheet.empty:
        st.warning(f"Coffee ID {df['id'].iloc[0]} was not found in Stock. Please select a valid Coffee ID.")
        return

    render_coffee_data_card(df_gsheet)
    with st.expander("Coffee Tasting Notes"):
        flavorNotes = notesGsheet(df_gsheet)
        input_df = initDF(flavorNotes, flavor_df_list)
        fig = flavorWheel(input_df)
        st.plotly_chart(fig, theme=None, use_container_width=True)
        render_tasting_notes_pills(input_df)

    density = df_gsheet['Density'].iloc[0]
    temp_brew = DensityToTemp(int(density))
    process = df_gsheet['Process'].iloc[0]
    height = df_gsheet['Height'].iloc[0]
    grinder_setting = df['grinder_micron'].iloc[0]
    strength = df['strength'].iloc[0]
    dose = df['dose'].iloc[0]
    taste_profile = df['taste_profile'].iloc[0]

    # Brewing Recipe
    coffee_water_ratio = CoffeeWaterRatio(strength, float(dose))

    _render_brew_summary_cards(
        density=density,
        temp_brew=temp_brew,
        grinder_setting=grinder_setting,
        dose=dose,
        strength=strength,
        coffee_water_ratio=coffee_water_ratio,
    )

    with st.expander("Density Reference ID"):
        _render_density_reference_grid()

    try:
        df_gsheet2_spro_all = dataGsheet2Spro(worksheet_dialin, df)
        spro_count = len(df_gsheet2_spro_all)
    except Exception:
        df_gsheet2_spro_all = pd.DataFrame()
        spro_count = 0

    try:
        df_gsheet2_filter_all = dataGsheet2Filter(worksheet_dialin, df)
        filter_count = len(df_gsheet2_filter_all)
    except Exception:
        df_gsheet2_filter_all = pd.DataFrame()
        filter_count = 0

    with st.expander("Auto Recipe"):
        auto_cols = st.columns([1.05, 1.05, 1.2, 1.2, 1.6])
        if auto_cols[0].button("Spro Recipe", key="btn_spro_recipe"):
            st.session_state.auto_recipe_view = "spro_recipe"
        if auto_cols[1].button("Filter Recipe", key="btn_filter_recipe"):
            st.session_state.auto_recipe_view = "filter_recipe"
        if auto_cols[2].button(f"Spro Dialed ({spro_count})", key="btn_spro_dialed"):
            st.session_state.auto_recipe_view = "spro_dialed"
        if auto_cols[3].button(f"Filter Dialed ({filter_count})", key="btn_filter_dialed"):
            st.session_state.auto_recipe_view = "filter_dialed"

        active_auto_view = st.session_state.get("auto_recipe_view")

        if active_auto_view == "spro_recipe":
            t, b, g, y, m = DensityCompass(int(density), float(dose), process, int(height))
            _render_recipe_metric_grid(
                "Spro Recipe Estimate",
                [
                    ("Temperature", f"{t}°C"),
                    ("DF64 SSP MP", g),
                    ("Pressure", f"{b} bar"),
                    ("Dose", f"{float(dose):g} g"),
                    ("Yield", f"{round(y, 1):g} g"),
                    ("Ratio", f"1:{round(y / dose, 2):g}"),
                    ("Milk / Water", f"{round(m, 1):g} ml"),
                    ("Milk / Water Ratio", round(m / y, 2)),
                ],
            )

        elif active_auto_view == "filter_recipe":
            t, r, g, d, rec = DensityFilter(int(density), float(dose), taste_profile, process, int(height))
            _render_recipe_metric_grid(
                "Filter Recipe Estimate",
                [
                    ("Temperature", f"{t}°C"),
                    ("DF64 SSP MP", g),
                    ("C40 Clicks", round(g * 13.5 / 30, 1)),
                    ("Grind Size", f"{round(g * 13.5):g} µm"),
                    ("Ratio", f"1:{r}"),
                    ("Dripper", d),
                    ("Recipe", rec),
                ],
                subtitle=f"Recommended: {d} dripper · {rec} recipe",
            )

        elif active_auto_view == "spro_dialed":
            df_gsheet2 = df_gsheet2_spro_all.copy()
            enable_filter = st.checkbox('Enable filter')
            if enable_filter:
                spro_numeric_filter_columns = [
                    'rating', 'dose_g', 'yield_ml', 'time_s',
                    'temperature', 'fragrance_aroma', 'aftertaste', 'acidity',
                    'sweetness', 'flavor', 'mouthfeel',
                ]
                spro_text_filter_columns = [
                    'grinder', 'grinder_setting', 'brew_method',
                    'notes_recipe', 'notes',
                ]

                selected_numeric_filter_columns = st.multiselect(
                    'Numeric filter columns',
                    spro_numeric_filter_columns,
                    default=[],
                    key='selected_numeric_filter_columns_spro',
                )

                for filter_column in selected_numeric_filter_columns:
                    valid_values = df_gsheet2[filter_column].dropna()
                    default_value = float(valid_values.iloc[0]) if not valid_values.empty else 0.0
                    min_value = float(valid_values.min()) if not valid_values.empty else 0.0
                    max_value = float(valid_values.max()) if not valid_values.empty else 0.0

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.write(filter_column)
                    with col2:
                        operator = st.selectbox(
                            f'Operator for {filter_column}',
                            ['>', '<', '>=', '<=', '==', '!='],
                            key=f'op_{filter_column}',
                        )
                    with col3:
                        value = st.number_input(
                            f'Value for {filter_column}',
                            min_value=min_value,
                            max_value=max_value,
                            value=default_value,
                            key=f'val_{filter_column}',
                        )

                    df_gsheet2 = apply_numeric_operator_filter(
                        df_gsheet2, filter_column, operator, value
                    )

                selected_text_filter_columns = st.multiselect(
                    'Text filter columns',
                    spro_text_filter_columns,
                    default=[],
                    key='selected_text_filter_columns_spro',
                )

                for filter_column in selected_text_filter_columns:
                    search_text = st.text_input(
                        f'Type text for {filter_column}',
                        key=f'search_text_{filter_column}',
                    )

                    df_gsheet2 = apply_contains_text_filter(
                        df_gsheet2, filter_column, search_text
                    )
            
            if 'selected_columns_spro' not in st.session_state:
                st.session_state.selected_columns_spro = df_gsheet2.columns.tolist()
            enable_remove_columns_spro = st.checkbox(
                'Enable remove columns',
                key='enable_remove_columns_spro',
            )
            if enable_remove_columns_spro:
                columns = st.multiselect(
                    'Select columns to display',
                    df_gsheet2.columns.tolist(),
                    default=st.session_state.selected_columns_spro,
                    key='selected_columns_spro_multiselect',
                )
                st.session_state.selected_columns_spro = columns
            else:
                columns = df_gsheet2.columns.tolist()
            st.write(df_gsheet2[columns])
            enable_espresso_visualizer = st.checkbox(
                'Enable Espresso Dial-in Visualizer',
                key='enable_espresso_dialin_visualizer',
            )
            if enable_espresso_visualizer:
                st.markdown('#### Espresso Dial-in Visualizer')
                render_recipe_dialin_selector(
                    df_gsheet2.reset_index(drop=True),
                    'recipe_espresso',
                    'Espresso Dial-in',
                )

        elif active_auto_view == "filter_dialed":
            df_gsheet2_filter = df_gsheet2_filter_all.copy()
            enable_filter_dialed = st.checkbox('Enable filter', key='enable_filter_dialed')
            if enable_filter_dialed:
                filter_numeric_filter_columns = [
                    'rating', 'dose_g', 'yield_ml', 'time_s',
                    'temperature', 'fragrance_aroma', 'aftertaste', 'acidity',
                    'sweetness', 'flavor', 'mouthfeel', 'ratio',
                ]
                filter_text_filter_columns = [
                    'grinder', 'grinder_setting', 'brew_method',
                    'brew_tool', 'notes_recipe', 'notes',
                ]

                selected_numeric_filter_columns = st.multiselect(
                    'Numeric filter columns',
                    filter_numeric_filter_columns,
                    default=[],
                    key='selected_numeric_filter_columns_filter',
                )

                for filter_column in selected_numeric_filter_columns:
                    valid_values = df_gsheet2_filter[filter_column].dropna()
                    default_value = float(valid_values.iloc[0]) if not valid_values.empty else 0.0
                    min_value = float(valid_values.min()) if not valid_values.empty else 0.0
                    max_value = float(valid_values.max()) if not valid_values.empty else 0.0

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.write(filter_column)
                    with col2:
                        operator = st.selectbox(
                            f'Operator for {filter_column}',
                            ['>', '<', '>=', '<=', '==', '!='],
                            key=f'filter_op_{filter_column}',
                        )
                    with col3:
                        value = st.number_input(
                            f'Value for {filter_column}',
                            min_value=min_value,
                            max_value=max_value,
                            value=default_value,
                            key=f'filter_val_{filter_column}',
                        )

                    df_gsheet2_filter = apply_numeric_operator_filter(
                        df_gsheet2_filter, filter_column, operator, value
                    )

                selected_text_filter_columns = st.multiselect(
                    'Text filter columns',
                    filter_text_filter_columns,
                    default=[],
                    key='selected_text_filter_columns_filter',
                )

                for filter_column in selected_text_filter_columns:
                    search_text = st.text_input(
                        f'Type text for {filter_column}',
                        key=f'filter_search_text_{filter_column}',
                    )

                    df_gsheet2_filter = apply_contains_text_filter(
                        df_gsheet2_filter, filter_column, search_text
                    )

            if 'selected_columns_filter' not in st.session_state:
                st.session_state.selected_columns_filter = df_gsheet2_filter.columns.tolist()
            enable_remove_columns_filter = st.checkbox(
                'Enable remove columns',
                key='enable_remove_columns_filter',
            )
            if enable_remove_columns_filter:
                columns_filter = st.multiselect(
                    'Select columns to display',
                    df_gsheet2_filter.columns.tolist(),
                    default=st.session_state.selected_columns_filter,
                    key='selected_columns_filter_multiselect',
                )
                st.session_state.selected_columns_filter = columns_filter
            else:
                columns_filter = df_gsheet2_filter.columns.tolist()
            st.write(df_gsheet2_filter[columns_filter])
            enable_filter_visualizer = st.checkbox(
                'Enable Filter Dial-in Visualizer',
                key='enable_filter_dialin_visualizer',
            )
            if enable_filter_visualizer:
                st.markdown('#### Filter Dial-in Visualizer')
                render_recipe_dialin_selector(
                    df_gsheet2_filter.reset_index(drop=True),
                    'recipe_filter',
                    'Filter Dial-in',
                )

    with st.expander("Recipe Guide"):
        guide_row1 = st.columns([1.15, 1.05, 1.1, 0.95, 1.4])
        if guide_row1[0].button("Recipe 1: Hoffman", key="btn_guide_hoffman"):
            st.session_state.selected_recipe_guide = "hoffman"
        if guide_row1[1].button("Recipe 2: Tetsu", key="btn_guide_tetsu"):
            st.session_state.selected_recipe_guide = "tetsu"
        if guide_row1[2].button("Recipe 3: 5 Pour", key="btn_guide_5pour"):
            st.session_state.selected_recipe_guide = "5pour"
        if guide_row1[3].button("Recipe 4: Iced", key="btn_guide_iced"):
            st.session_state.selected_recipe_guide = "iced"
        if guide_row1[4].button("Recipe 5: Cold Immersion", key="btn_guide_cold"):
            st.session_state.selected_recipe_guide = "cold"

        guide_row2 = st.columns([1.3, 4.35])
        if guide_row2[0].button("Recipe 6: 1–2–1 Gabi", key="btn_guide_gabi"):
            st.session_state.selected_recipe_guide = "gabi"

        selected_guide = st.session_state.get("selected_recipe_guide")
        if selected_guide == "hoffman":
            bloom = int(dose * 3)
            pour2 = int(coffee_water_ratio * 0.6)
            total = int(coffee_water_ratio)
            _render_recipe_guide_card(
                "Recipe 1: Hoffman (6-4)",
                [
                    ("Bloom (1st Pour)", f"{bloom} ml"),
                    ("2nd Pour", f"{pour2} ml (remaining after 2nd pour: {total - pour2} ml)"),
                    ("Final Target", f"{total} ml"),
                ],
            )
        elif selected_guide == "tetsu":
            p1 = int(coffee_water_ratio * 0.2)
            p2 = int(coffee_water_ratio * 0.4)
            p3 = int(coffee_water_ratio * 0.6)
            p4 = int(coffee_water_ratio * 0.8)
            total = int(coffee_water_ratio)
            _render_recipe_guide_card(
                "Recipe 2: Tetsu 4-6",
                [
                    ("Sweetness / Acidity (40%)", f"{p1} ml -> {p2} ml"),
                    ("Strength (60%)", f"{p3} ml -> {p4} ml -> {total} ml (remaining: {p3} ml)"),
                ],
            )
        elif selected_guide == "5pour":
            p1 = int(coffee_water_ratio * 0.15)
            p2 = int(coffee_water_ratio * 0.35)
            p3 = int(coffee_water_ratio * 0.55)
            p4 = int(coffee_water_ratio * 0.8)
            total = int(coffee_water_ratio)
            _render_recipe_guide_card(
                "Recipe 3: 5 Pour (1 Cup)",
                [
                    ("1st Pour (15%)", f"{p1} ml"),
                    ("2nd Pour (35%)", f"{p2} ml (remaining: {int(coffee_water_ratio - coffee_water_ratio * 0.35)} ml)"),
                    ("3rd Pour (55%)", f"{p3} ml (remaining: {int(coffee_water_ratio - coffee_water_ratio * 0.55)} ml)"),
                    ("4th Pour (80%)", f"{p4} ml"),
                    ("5th Pour (100%)", f"{total} ml"),
                ],
            )
        elif selected_guide == "iced":
            iced_g = int(coffee_water_ratio * 0.35)
            hot_ml = int(coffee_water_ratio * 0.65)
            each_pour = int(coffee_water_ratio * 0.65 / 3)
            _render_recipe_guide_card(
                "Recipe 4: Iced Coffee",
                [
                    ("Ice (35%)", f"{iced_g} g"),
                    ("Hot Water (65%)", f"{hot_ml} ml ({each_pour} ml each x 3 pours)"),
                ],
            )
        elif selected_guide == "cold":
            iced_g = int(coffee_water_ratio * 0.35)
            water_ml = int(coffee_water_ratio * 0.65)
            _render_recipe_guide_card(
                "Recipe 5: Cold Immersion",
                [
                    ("Ice (35%)", f"{iced_g} g"),
                    ("Water (65%)", f"{water_ml} ml"),
                ],
            )
        elif selected_guide == "gabi":
            p1 = int(dose * 4)
            total = int(coffee_water_ratio)
            _render_recipe_guide_card(
                "Recipe 6: 1–2–1 Gabi",
                [
                    ("1st Pour", f"{p1} ml"),
                    ("2nd Pour (Total)", f"{total} ml (remaining after 1st pour: {int(coffee_water_ratio - (dose * 4))} ml)"),
                ],
            )
