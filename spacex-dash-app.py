import pandas as pd
import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.express as px

# Cargar el dataset de SpaceX descargado
spacex_df = pd.read_csv("spacex_launch_dash.csv")
max_payload = spacex_df['Payload Mass (kg)'].max()
min_payload = spacex_df['Payload Mass (kg)'].min()

# Inicializar la aplicación Dash
app = dash.Dash(__name__)

# Definir el diseño de la interfaz (Layout)
app.layout = html.Div(children=[
    html.H1('SpaceX Launch Records Dashboard',
            style={'textAlign': 'center', 'color': '#503D36', 'font-family': 'Arial', 'font-size': 40}),
    
    # TASK 1: Componente Dropdown para la selección de sitios de lanzamiento
    dcc.Dropdown(
        id='site-dropdown',
        options=[
            {'label': 'All Sites', 'value': 'ALL'},
            {'label': 'CCAFS SLC-40', 'value': 'CCAFS SLC-40'},
            {'label': 'VAFB SLC-4E', 'value': 'VAFB SLC-4E'},
            {'label': 'KSC LC-39A', 'value': 'KSC LC-39A'},
            {'label': 'CCAFS LC-40', 'value': 'CCAFS LC-40'}
        ],
        value='ALL',
        placeholder="Select a Launch Site here",
        searchable=True,
        style={'width': '80%', 'padding': '3px', 'font-size': '20px', 'text-align-last': 'center'}
    ),
    html.Br(),

    # TASK 2: Gráfico de pastel para los lanzamientos exitosos
    html.Div(dcc.Graph(id='success-pie-chart')),
    html.Br(),

    html.P("Payload range (Kg):", style={'font-size': '20px', 'font-family': 'Arial'}),
    
    # TASK 3: Componente Range Slider para filtrar por masa de carga útil
    dcc.RangeSlider(
        id='payload-slider',
        min=0,
        max=10000,
        step=1000,
        marks={i: f'{i} Kg' for i in range(0, 10001, 2000)},
        value=[min_payload, max_payload]
    ),
    html.Br(),

    # TASK 4: Gráfico de dispersión para Carga útil vs. Resultado
    html.Div(dcc.Graph(id='success-payload-scatter-chart')),
])

# TASK 2 Callback: Lógica para renderizar el gráfico de pastel
@app.callback(
    Output(component_id='success-pie-chart', component_property='figure'),
    Input(component_id='site-dropdown', component_property='value')
)
def get_pie_chart(entered_site):
    if entered_site == 'ALL':
        # Si se seleccionan todos los sitios, mostrar la suma de éxitos agrupados por sitio
        fig = px.pie(
            spacex_df, 
            values='class', 
            names='Launch Site', 
            title='Total Successful Launches By All Sites'
        )
        return fig
    else:
        # Filtrar datos para el sitio específico seleccionado
        filtered_df = spacex_df[spacex_df['Launch Site'] == entered_site]
        # Contar éxitos (1) y fracasos (0) en el sitio seleccionado
        df_counts = filtered_df['class'].value_counts().reset_index()
        df_counts.columns = ['class', 'count']
        
        fig = px.pie(
            df_counts, 
            values='count', 
            names='class', 
            title=f'Total Success Launches for site {entered_site}'
        )
        return fig

# TASK 4 Callback: Lógica para renderizar el gráfico de dispersión con el slider
@app.callback(
    Output(component_id='success-payload-scatter-chart', component_property='figure'),
    [Input(component_id='site-dropdown', component_property='value'),
     Input(component_id='payload-slider', component_property='value')]
)
def get_scatter_chart(entered_site, payload_range):
    # Filtrar el DataFrame por el rango de peso del Slider
    low, high = payload_range
    mask = (spacex_df['Payload Mass (kg)'] >= low) & (spacex_df['Payload Mass (kg)'] <= high)
    df_slider = spacex_df[mask]
    
    if entered_site == 'ALL':
        fig = px.scatter(
            df_slider, 
            x='Payload Mass (kg)', 
            y='class',
            color='Booster Version Category',
            title='Correlation between Payload and Success for all Sites'
        )
        return fig
    else:
        # Filtrar también por el sitio seleccionado
        df_site_slider = df_slider[df_slider['Launch Site'] == entered_site]
        fig = px.scatter(
            df_site_slider, 
            x='Payload Mass (kg)', 
            y='class',
            color='Booster Version Category',
            title=f'Correlation between Payload and Success for site {entered_site}'
        )
        return fig

# Ejecutar el servidor web local
if __name__ == '__main__':
    app.run(port=8050)
    