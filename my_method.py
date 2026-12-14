import html
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go


def _prepare_radar_values(score, category):
    score_values = list(score)
    category_values = list(category)

    if len(score_values) > 1 and len(category_values) > 1:
        if score_values[0] == score_values[-1] and category_values[0] == category_values[-1]:
            score_values = score_values[:-1]
            category_values = category_values[:-1]

    closed_scores = score_values + [score_values[0]]
    closed_categories = category_values + [category_values[0]]
    return score_values, category_values, closed_scores, closed_categories

def CoffeeGsheetList(worksheet, predictedData): #display rec. coffee
    df_gsheet = pd.DataFrame(worksheet.get_all_records())
    df_gsheet = df_gsheet.astype(str)
    df_gsheet = df_gsheet[[
        'id', 'Coffee', 'Notes', 'Card', 'Category', 'Price'            
        ]]

    #select row based on Category
    df_gsheet = df_gsheet.loc[df_gsheet['Category'] == predictedData].loc[df_gsheet['Price'] != '']
    display_df = df_gsheet[['Coffee', 'Notes', 'Price', 'Card']]

    return display_df
    
def radar_chart(score, category, name): #(score taken from user input, category is label name of that score, name is coffee selected)
    _, category_values, closed_scores, closed_categories = _prepare_radar_values(score, category)

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=closed_scores,
            theta=closed_categories,
            fill='toself',
            mode='lines+markers',
            line=dict(color='#B45309', width=3),
            marker=dict(size=7, color='#F59E0B', line=dict(color='#FFF7ED', width=1.5)),
            fillcolor='rgba(245, 158, 11, 0.28)',
            hovertemplate='%{theta}: %{r}<extra></extra>',
            name=name,
        )
    )
    fig.update_layout(
        title=dict(
            text=f'Coffee Profile: {name}',
            x=0.5,
            xanchor='center',
            font=dict(size=24, color='#2B2118'),
        ),
        template='plotly_white',
        paper_bgcolor='#FFF9F0',
        plot_bgcolor='#FFF9F0',
        margin=dict(t=80, l=40, r=40, b=40),
        height=520,
        showlegend=False,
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

def radar_chart_compare(score, category, name): #(score taken from user input, category is label name of that score, name is coffee selected)
    score_values, category_values, closed_scores, closed_categories = _prepare_radar_values(score, category)
    comparison_scores = [min(value + 1, 5) for value in score_values]
    closed_comparison_scores = comparison_scores + [comparison_scores[0]]

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=closed_scores,
            theta=closed_categories,
            fill='toself',
            mode='lines+markers',
            line=dict(color='#B45309', width=3),
            marker=dict(size=7, color='#F59E0B', line=dict(color='#FFF7ED', width=1.5)),
            fillcolor='rgba(245, 158, 11, 0.24)',
            hovertemplate='%{theta}: %{r}<extra>Current</extra>',
            name='Current',
        )
    )
    fig.add_trace(
        go.Scatterpolar(
            r=closed_comparison_scores,
            theta=closed_categories,
            fill='toself',
            mode='lines+markers',
            line=dict(color='#2563EB', width=3),
            marker=dict(size=7, color='#60A5FA', line=dict(color='#EFF6FF', width=1.5)),
            fillcolor='rgba(37, 99, 235, 0.16)',
            hovertemplate='%{theta}: %{r}<extra>Comparison</extra>',
            name='Comparison',
        )
    )
    fig.update_layout(
        title=dict(
            text=f'Coffee Profile: {name}',
            x=0.5,
            xanchor='center',
            font=dict(size=24, color='#2B2118'),
        ),
        template='plotly_white',
        paper_bgcolor='#FFF9F0',
        plot_bgcolor='#FFF9F0',
        margin=dict(t=80, l=40, r=40, b=40),
        height=520,
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.05,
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


def radar_chart_cva(desc_scores, aff_scores, categories, name, aff_fragrance, aff_aroma, aff_aftertaste):
    """Render a combined CVA radar chart (Descriptive vs Affective) and separate metric bars below."""
    _, _, closed_desc, closed_categories = _prepare_radar_values(desc_scores, categories)
    _, _, closed_aff, _ = _prepare_radar_values(aff_scores, categories)

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=closed_desc,
            theta=closed_categories,
            fill='toself',
            mode='lines+markers',
            line=dict(color='#B45309', width=3),
            marker=dict(size=7, color='#F59E0B', line=dict(color='#FFF7ED', width=1.5)),
            fillcolor='rgba(245, 158, 11, 0.24)',
            hovertemplate='%{theta}: %{r:.1f}<extra>Descriptive (Intensity)</extra>',
            name='Descriptive (Intensity)',
        )
    )
    fig.add_trace(
        go.Scatterpolar(
            r=closed_aff,
            theta=closed_categories,
            mode='lines+markers',
            line=dict(color='#2563EB', width=2.5, dash='dash'),
            marker=dict(size=8, color='#FFFFFF', line=dict(color='#2563EB', width=2)),
            hovertemplate='%{theta}: %{r:.1f}<extra>Affective (Quality)</extra>',
            name='Affective (Quality)',
        )
    )
    fig.update_layout(
        title=dict(
            text=f'Coffee Profile: {name}',
            x=0.5,
            xanchor='center',
            font=dict(size=24, color='#2B2118'),
        ),
        template='plotly_white',
        paper_bgcolor='#FFF9F0',
        plot_bgcolor='#FFF9F0',
        margin=dict(t=95, l=40, r=40, b=40),
        height=520,
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.06,
            xanchor='center',
            x=0.5,
            font=dict(size=13, color='#2B2118'),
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

    extra_metrics = [
        ('Fragrance (Dry)', float(aff_fragrance)),
        ('Aroma (Wet)', float(aff_aroma)),
        ('Aftertaste', float(aff_aftertaste)),
    ]
    metric_cards = []
    for label, val in extra_metrics:
        pct = max(0.0, min(100.0, (val / 5.0) * 100.0))
        metric_cards.append(
            f'<div style="background-color:#FAF7F2; border:1px solid #E6DCD0; '
            f'border-radius:12px; padding:12px 14px;">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">'
            f'<span style="font-size:0.9rem; color:#4A3B2C; font-weight:500;">{html.escape(label)}</span>'
            f'<span style="font-size:0.95rem; color:#B45309; font-weight:700;">{val:.1f}</span>'
            f'</div>'
            f'<div style="width:100%; height:7px; background-color:#E6DCD0; border-radius:999px; overflow:hidden;">'
            f'<div style="width:{pct:.1f}%; height:100%; background-color:#D97706; border-radius:999px;"></div>'
            f'</div>'
            f'</div>'
        )

    st.markdown(
        '<div style="background-color:#FFFFFF; border:1px solid #E6DCD0; border-radius:16px; '
        'padding:16px 18px; margin-top:-8px; margin-bottom:18px; '
        'box-shadow:0 4px 16px rgba(45, 34, 25, 0.04);">'
        '<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(180px, 1fr)); gap:12px;">'
        + ''.join(metric_cards)
        + '</div>'
        '<div style="font-size:0.82rem; color:#6B5B4D; margin-top:10px;">'
        'Fragrance/Aroma quality on the radar averages Fragrance (Dry) &amp; Aroma (Wet); '
        'Aftertaste has no CVA intensity axis.'
        '</div>'
        '</div>',
        unsafe_allow_html=True,
    )

def _normalize_coffee_id(value):
    text = str(value).strip()
    if not text:
        return ''
    try:
        return str(int(text))
    except ValueError:
        return text


@st.cache_data(ttl=300, show_spinner=False)
def _fetch_coffee_stock_options(_worksheet, sheet_key):
    """Fetch and cache (raw_id, coffee_name) pairs from the Stock worksheet."""
    try:
        records = _worksheet.get_all_records()
    except Exception:
        return []

    rows = []
    for row in records:
        raw_id = str(row.get('id', '')).strip()
        if not raw_id:
            continue
        coffee_name = str(row.get('Coffee', '')).strip()
        rows.append((raw_id, coffee_name))
    return rows


def sidebar_coffee_id_selector(worksheet, key_prefix='default', default_id=1):
    """Render a Coffee ID input with a synced Coffee Name dropdown below it."""
    sheet_id = getattr(getattr(worksheet, 'spreadsheet', None), 'id', 'default')
    sheet_title = getattr(worksheet, 'title', 'Stock')
    stock_rows = _fetch_coffee_stock_options(worksheet, f'{sheet_id}:{sheet_title}')

    options = []
    norm_to_option = {}
    option_to_raw_id = {}
    norm_to_raw_id = {}

    for raw_id, coffee_name in stock_rows:
        norm_id = _normalize_coffee_id(raw_id)
        label = f'ID {raw_id} — {coffee_name}' if coffee_name else f'ID {raw_id}'
        if label not in option_to_raw_id:
            options.append(label)
            option_to_raw_id[label] = raw_id
        if norm_id not in norm_to_option:
            norm_to_option[norm_id] = label
            norm_to_raw_id[norm_id] = raw_id

    id_key = f'{key_prefix}_coffee_id_input'
    select_key = f'{key_prefix}_coffee_select'

    if id_key not in st.session_state:
        st.session_state[id_key] = str(default_id)
    if select_key not in st.session_state:
        norm_default = _normalize_coffee_id(st.session_state[id_key])
        st.session_state[select_key] = norm_to_option.get(norm_default)

    def _sync_select_from_id():
        norm_val = _normalize_coffee_id(st.session_state.get(id_key, ''))
        st.session_state[select_key] = norm_to_option.get(norm_val)

    def _sync_id_from_select():
        selected = st.session_state.get(select_key)
        if selected in option_to_raw_id:
            st.session_state[id_key] = option_to_raw_id[selected]

    st.sidebar.text_input(
        'Coffee ID',
        key=id_key,
        on_change=_sync_select_from_id,
    )

    if options:
        st.sidebar.selectbox(
            'Coffee Name',
            options=options,
            index=None,
            placeholder='ID not found in Stock',
            key=select_key,
            label_visibility='collapsed',
            on_change=_sync_id_from_select,
        )
    else:
        st.sidebar.caption('Coffee Stock list unavailable')

    raw_val = str(st.session_state.get(id_key, default_id)).strip()
    norm_val = _normalize_coffee_id(raw_val)
    matched_raw = norm_to_raw_id.get(norm_val, raw_val)
    try:
        return int(matched_raw)
    except ValueError:
        return matched_raw if matched_raw else default_id


def _format_unit_value(value, unit_suffix):
    text = str(value).strip()
    if not text or text.lower() in ('nan', 'none', '-'):
        return ''
    if text.lower().endswith(unit_suffix.lower().strip()):
        return text
    return f'{text}{unit_suffix}'


def render_coffee_data_card(df_gsheet):
    """Render a single selected coffee's attributes as a responsive card grid."""
    if df_gsheet is None or df_gsheet.empty:
        return

    row = df_gsheet.iloc[0]
    coffee_name = str(row.get('Coffee', '')).strip()
    coffee_id = str(row.get('id', '')).strip()

    fields = []
    field_specs = [
        ('Process', str(row.get('Process', '')).strip()),
        ('Roast Profile', str(row.get('Roast Profile', '')).strip()),
        ('Density', _format_unit_value(row.get('Density', ''), ' g/L')),
        ('Age (today)', _format_unit_value(row.get('Age (rdtotoday)', ''), 'd')),
        ('Age (freeze)', _format_unit_value(row.get('Age (rdtofreeze)', ''), 'd')),
        ('Location', str(row.get('Location', '')).strip()),
        ('Height', str(row.get('Height', '')).strip()),
    ]
    for label, val in field_specs:
        if val and val.lower() not in ('nan', 'none'):
            fields.append((label, val, False))

    notes_val = str(row.get('Notes', '')).strip()
    if notes_val and notes_val.lower() not in ('nan', 'none'):
        fields.append(('Notes', notes_val, True))

    cards_html = []
    for label, val, full_width in fields:
        span_style = 'grid-column: 1 / -1;' if full_width else ''
        cards_html.append(
            f'<div style="background-color:#FAF7F2; border:1px solid #E6DCD0; '
            f'border-radius:12px; padding:12px 14px; {span_style}">'
            f'<div style="font-size:0.8rem; color:#6B5B4D; font-weight:500; margin-bottom:4px;">'
            f'{html.escape(label)}</div>'
            f'<div style="font-size:1rem; color:#2D2219; font-weight:600; line-height:1.35;">'
            f'{html.escape(val)}</div>'
            f'</div>'
        )

    id_badge = (
        f'<span style="font-size:0.8rem; color:#B45309; background-color:#FEF3C7; '
        f'border:1px solid #FDE68A; border-radius:999px; padding:3px 10px; font-weight:600;">'
        f'ID {html.escape(coffee_id)}</span>'
        if coffee_id
        else ''
    )

    title_block = (
        f'<div style="background-color:#FAF7F2; border:1px solid #E6DCD0; border-radius:12px; '
        f'padding:14px 16px; margin-bottom:12px;">'
        f'<div style="font-size:0.8rem; color:#6B5B4D; font-weight:500; margin-bottom:4px;">Coffee</div>'
        f'<div style="font-size:1.15rem; color:#2D2219; font-weight:700; line-height:1.3;">'
        f'{html.escape(coffee_name)}</div>'
        f'</div>'
        if coffee_name
        else ''
    )

    st.markdown(
        '<div class="coffee-card" style="padding:22px 24px; margin-bottom:24px;">'
        '<div style="display:flex; align-items:center; justify-content:space-between; '
        'gap:12px; margin-bottom:14px;">'
        '<h3 style="margin:0; font-size:1.45rem;">Coffee Data</h3>'
        f'{id_badge}'
        '</div>'
        f'{title_block}'
        '<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(170px, 1fr)); gap:12px;">'
        + ''.join(cards_html)
        + '</div>'
        '</div>',
        unsafe_allow_html=True,
    )


def dataGsheet(worksheet, df): # (worksheet is 1st Gsheet, df is user input form)
    df_gsheet = pd.DataFrame(worksheet.get_all_records())
    df_gsheet = df_gsheet.astype(str)
    df_gsheet = df_gsheet[[
        'id', 'Coffee', 'Notes', 'Process', 'Roast Profile', 'Age (rdtotoday)', 'Age (rdtofreeze)','Density'
        ]]

    #select row based on id
    values_list = df_gsheet.loc[df_gsheet['id'] == str(df['id'].iloc[0])]
    return values_list #return pandas df

#Select flavor notes based on id
def notesGsheet(df_gsheet):
    values_list_notes = df_gsheet['Notes']
    values_list_notes = [x for xs in values_list_notes for x in xs.split(',')]
    values_list_notes = [x.strip(' ') for x in values_list_notes]
    return values_list_notes #return tasting notes [' ', ' ', ] 1d array

#Matching and selecting flavor notes from database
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
                input_df = pd.concat([input_df, notes_df], ignore_index=True)

    return input_df # return df 3 columns - selected tasting notes, in FlavorWheelRaw.csv format

FLAVOR_PALETTE = {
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


# Initiate flavor wheel that matched and selected
def flavorWheel(input_df): # input in FlavorWheelRaw.csv format
    fig = px.sunburst(
        input_df,
        path=['Parent', 'Child', 'Grandchild'],
        color='Parent',
        color_discrete_map=FLAVOR_PALETTE,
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


def render_tasting_notes_pills(input_df):
    """Render colored-dot pill badges for each tasting note below the flavor wheel."""
    if input_df is None or input_df.empty:
        return

    pills_html = []
    seen = set()
    for _, row in input_df.iterrows():
        note = str(row.get('Grandchild', '')).strip()
        parent = str(row.get('Parent', '')).strip()
        if not note or (note, parent) in seen:
            continue
        seen.add((note, parent))
        dot_color = FLAVOR_PALETTE.get(parent, '#6B5B4D')
        safe_note = html.escape(note)
        safe_parent = html.escape(parent)
        parent_span = (
            f'<span style="color:#6B5B4D; font-weight:400;">({safe_parent})</span>'
            if safe_parent
            else ''
        )
        pills_html.append(
            '<span style="display:inline-flex; align-items:center; gap:8px; '
            'background-color:#FFFDF8; border:1px solid #E6DCD0; border-radius:999px; '
            'padding:6px 14px; font-size:0.95rem; line-height:1.2; '
            'box-shadow:0 1px 3px rgba(45,34,25,0.04);">'
            f'<span style="width:10px; height:10px; border-radius:50%; background-color:{dot_color}; '
            'display:inline-block; flex-shrink:0;"></span>'
            f'<span style="color:#2D2219; font-weight:600;">{safe_note}</span>'
            f'{parent_span}'
            '</span>'
        )

    if not pills_html:
        return

    st.markdown(
        '<div style="display:flex; flex-wrap:wrap; justify-content:center; gap:10px; '
        'margin-top:8px; margin-bottom:20px;">'
        + ''.join(pills_html)
        + '</div>',
        unsafe_allow_html=True,
    )


def render_flavor_wheel(input_df):
    """Render the flavor wheel chart and its tasting-note bullet pills."""
    fig = flavorWheel(input_df)
    st.plotly_chart(fig, theme=None, use_container_width=True)
    render_tasting_notes_pills(input_df)

def inject_custom_css():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Playfair+Display:ital,wght@0,600;0,700;1,600&display=swap');

        /* Apply modern clean fonts globally */
        html, body, [class*="css"], [class*="st-"] {
            font-family: 'Plus Jakarta Sans', sans-serif !important;
        }

        /* Styling titles and headers with elegant serif */
        h1, h2, h3, h4, h5, h6 {
            font-family: 'Playfair Display', serif !important;
            color: #2D2219 !important;
            font-weight: 700 !important;
        }

        /* Premium background texture */
        [data-testid="stAppViewContainer"] {
            background-color: #FAF7F2 !important;
            background-image: radial-gradient(#F3EDE2 1.5px, transparent 1.5px) !important;
            background-size: 24px 24px !important;
        }

        /* Sidebar Styling */
        [data-testid="stSidebar"] {
            background-color: #F3EDE2 !important;
            border-right: 1px solid #E6DCD0 !important;
        }

        /* Styled Card wrapper */
        .coffee-card {
            background-color: #FFFFFF;
            border: 1px solid #E6DCD0;
            border-radius: 16px;
            padding: 24px;
            box-shadow: 0 4px 20px rgba(45, 34, 25, 0.03);
            margin-bottom: 24px;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }
        .coffee-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 30px rgba(45, 34, 25, 0.08);
            border-color: #d97706;
        }

        /* Elegant Gradient Header */
        .header-container {
            background: linear-gradient(135deg, #2D2219 0%, #4E3629 100%);
            color: #FAF7F2 !important;
            padding: 36px 28px;
            border-radius: 16px;
            margin-bottom: 32px;
            box-shadow: 0 8px 32px rgba(45, 34, 25, 0.15);
        }
        .header-container h1 {
            color: #FAF7F2 !important;
            margin: 0 0 8px 0 !important;
            font-size: 2.5rem !important;
        }
        .header-container p {
            color: #FAF7F2 !important;
            font-size: 1.1rem !important;
            opacity: 0.9;
            margin: 0 !important;
        }

        /* Smooth inputs and selects */
        div[data-baseweb="select"] > div {
            border-radius: 8px !important;
            border-color: #E6DCD0 !important;
        }
        
        /* Modern Streamlit Buttons */
        div[data-testid="stButton"] button {
            background-color: #FAF7F2 !important;
            color: #d97706 !important;
            border: 2px solid #d97706 !important;
            border-radius: 24px !important;
            padding: 8px 24px !important;
            font-weight: 600 !important;
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
            box-shadow: 0 2px 4px rgba(45, 34, 25, 0.03) !important;
            width: auto !important;
        }
        div[data-testid="stButton"] button:hover {
            background-color: #d97706 !important;
            color: #FAF7F2 !important;
            box-shadow: 0 4px 12px rgba(217, 119, 6, 0.3) !important;
            transform: translateY(-1px) !important;
            border-color: #d97706 !important;
        }
        div[data-testid="stButton"] button:active {
            transform: translateY(1px) !important;
        }

        /* Forms, inputs and text areas styling */
        div[data-testid="stForm"] {
            background-color: #FFFFFF !important;
            border: 1px solid #E6DCD0 !important;
            border-radius: 16px !important;
            padding: 24px !important;
            box-shadow: 0 4px 20px rgba(45, 34, 25, 0.04) !important;
        }

        /* Clean card-like Expander styling */
        div[data-testid="stExpander"] {
            background-color: #FFFFFF !important;
            border: 1px solid #E6DCD0 !important;
            border-radius: 16px !important;
            box-shadow: 0 4px 20px rgba(45, 34, 25, 0.03) !important;
            margin-bottom: 18px !important;
            overflow: hidden !important;
        }
        div[data-testid="stExpander"] details {
            border: none !important;
            background-color: #FFFFFF !important;
        }
        div[data-testid="stExpander"] summary {
            background-color: #FCF9F4 !important;
            padding: 14px 20px !important;
            font-weight: 600 !important;
            color: #2D2219 !important;
            border-bottom: 1px solid transparent !important;
            transition: background-color 0.2s ease !important;
        }
        div[data-testid="stExpander"] details[open] > summary {
            border-bottom: 1px solid #EFE7DC !important;
        }
        div[data-testid="stExpander"] summary:hover {
            background-color: #F7F1E8 !important;
        }
        div[data-testid="stExpander"] summary svg {
            color: #B45309 !important;
        }
        div[data-testid="stExpander"] [data-testid="stExpanderDetails"] {
            padding: 18px 20px 20px 20px !important;
            background-color: #FFFFFF !important;
        }

        /* Styled links */
        a {
            color: #d97706 !important;
            text-decoration: none !important;
            font-weight: 500 !important;
            transition: color 0.2s ease !important;
        }
        a:hover {
            color: #b45309 !important;
            text-decoration: underline !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

