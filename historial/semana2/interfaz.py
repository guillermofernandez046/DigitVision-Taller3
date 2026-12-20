from contextlib import contextmanager

from sklearn.datasets import load_digits
import httpx
import ipywidgets as w
from IPython.display import display
from fastapi.testclient import TestClient
from app.main import app


@contextmanager
def service(url):
    with (httpx.Client(base_url=url, trust_env=False) if url else TestClient(app)) as client:
        yield client


def dashboard(sample):
    grid = w.GridBox(layout=w.Layout(grid_template_columns='repeat(8, 34px)', grid_gap='3px'))
    level = w.IntSlider(value=16, min=0, max=16, description='Intensidad')
    endpoint = w.Dropdown(options=[('Integrado',''), ('Local · 8003','http://127.0.0.1:8003'),
                                   ('Docker · 8004','http://127.0.0.1:8004')], description='API')
    output = w.HTML()
    images, labels = load_digits(return_X_y=True)
    examples = {d: images[labels == d][:3].astype(int).tolist() for d in range(10)}
    digit = w.Dropdown(options=list(range(10)), value=7, description='Dígito')
    variant = w.ToggleButtons(options=[('A',0), ('B',1), ('C',2)],
                              description='Muestra', style={'button_width':'48px'})
    note = w.HTML()
    expected = 7
    pixels = list(sample)
    cells = [w.Button(layout=w.Layout(width='34px', height='34px')) for _ in pixels]
    grid.children = cells

    def render(*args):
        for cell, x in zip(cells, pixels):
            cell.style.button_color = f'rgb({12+x*5},{25+x*13},{48+x*10})'
            cell.tooltip = str(x)
        note.value = ('Dibujo libre' if expected is None else f'<b>Etiqueta esperada · {expected}</b>')
        output.value = 'Pulsa Reconocer para consultar la API.'

    def paint(i):
        nonlocal expected
        expected = None
        pixels[i] = 0 if pixels[i] == level.value else level.value
        render()

    def replace(values, label=None):
        nonlocal expected
        expected = label
        pixels[:] = values
        render()

    def predict(_):
        if not any(pixels):
            output.value = 'Marca algunos píxeles antes de predecir.'
            return
        try:
            with service(endpoint.value) as client:
                status = client.get('/health').raise_for_status().json()
                result = client.post('/predict', json={'pixels':pixels}).raise_for_status().json()
            output.value = (f"<b style='font-size:24px'>Dígito {int(result['predicted_digit'])}</b>"
                            f"<br>API · {status['status']} · Modelo v{result['model_version']}")
            if expected is not None:
                match = int(result['predicted_digit']) == expected
                output.value += '<br><b>' + ('Coincide' if match else 'No coincide') + '</b>'
        except httpx.HTTPError:
            output.value = 'No se pudo consultar la API. Revisa el puerto o usa el modo integrado.'

    for i, cell in enumerate(cells):
        cell.on_click(lambda _, i=i: paint(i))
    endpoint.observe(render, names='value')
    run = w.Button(description='Reconocer', button_style='success')
    reset = w.Button(description='Limpiar')
    example = w.Button(description='Ejemplo original · 7')
    def load_example(*args):
        replace(examples[digit.value][variant.value], digit.value)

    digit.observe(load_example, names='value')
    variant.observe(load_example, names='value')
    reload_sample = w.Button(description='Restaurar muestra')
    reload_sample.on_click(load_example)
    run.on_click(predict)
    reset.on_click(lambda _: replace([0]*64))
    example.on_click(lambda _: replace(sample, 7))
    render()
    controls = w.VBox([endpoint, digit, variant, w.HBox([reload_sample, example]),
                       level, w.HBox([run, reset]), output])
    display(w.VBox([w.HTML('<b>30 ejemplos de load_digits</b> · Elige un dígito y una muestra A, B o C. '
                           'Pulsa Reconocer para comparar.'),
                    w.HBox([w.VBox([grid, note]), controls],
                           layout=w.Layout(flex_flow='row wrap', grid_gap='16px'))]))
    return cells, run, reset, example, output
