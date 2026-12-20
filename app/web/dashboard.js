'use strict';
const $ = id => document.getElementById(id);
const grid = $('grid');
let pixels = Array(64).fill(0);
let examples, digit = 7, variant = 0, revision = 0, stroke, busy = false;

function button(parent, label, action) {
  const el = document.createElement('button');
  el.textContent = label;
  el.onclick = action;
  parent.append(el);
  return el;
}

function reset(source, expected = '–') {
  revision++;
  $('source').textContent = source;
  $('expected').textContent = expected;
  $('answer').textContent = $('time').textContent = '–';
  $('message').textContent = pixels.some(Boolean)
    ? 'Pulsa Reconocer para consultar el modelo.' : 'Dibuja un número o elige una muestra.';
  $('run').disabled = busy || !pixels.some(Boolean);
  for (const [group, index] of [['digits', digit], ['variants', variant]]) {
    Array.from($(group).children).forEach((btn, i) =>
      btn.setAttribute('aria-pressed', String(source.startsWith('Muestra') && index === i)));
  }
}

function render(i) {
  const x = pixels[i], cell = grid.children[i];
  cell.style.backgroundColor = 'rgb(' + [12+5*x,25+13*x,48+10*x].join(',') + ')';
  cell.setAttribute('aria-label', 'Fila ' + (1+Math.floor(i/8)) + ', columna ' + (1+i%8) + ', intensidad ' + x);
}
function load(values, source, expected) {
  pixels = values.slice();
  pixels.forEach((_, i) => render(i));
  reset(source, expected);
}
function paint(i, value) {
  pixels[i] = value;
  render(i);
  reset('Dibujo libre');
}
const color = i => pixels[i] === Number($('ink').value) ? 0 : Number($('ink').value);
pixels.forEach((_, i) => {
  const cell = button(grid, '', event => {
    if (event.detail === 0) paint(i, color(i));
  });
  cell.onpointerdown = event => {
    if (!event.isPrimary || event.button !== 0) return;
    grid.setPointerCapture(event.pointerId);
    stroke = {id:event.pointerId, last:i, value:color(i)};
    paint(i, stroke.value);
  };
  render(i);
});
grid.onlostpointercapture = () => { stroke = null; };
grid.onpointermove = event => {
  if (!stroke || event.pointerId !== stroke.id) return;
  const cell = document.elementFromPoint(event.clientX, event.clientY);
  const i = Array.prototype.indexOf.call(grid.children, cell);
  if (i < 0 || i === stroke.last) return;
  // Fill gaps when the pointer crosses several cells between events.
  const x = stroke.last % 8, y = Math.floor(stroke.last / 8);
  const dx = i % 8 - x, dy = Math.floor(i / 8) - y;
  const steps = Math.max(Math.abs(dx), Math.abs(dy));
  for (let k=1; k<=steps; k++) {
    paint(8*Math.round(y+dy*k/steps)+Math.round(x+dx*k/steps), stroke.value);
  }
  stroke.last = i;
};
$('ink').oninput = () => { $('level').value = $('ink').value; };
$('clear').onclick = () => load(Array(64).fill(0), 'Dibujo libre');

async function request(url, options = {}) {
  const response = await fetch(url, {...options, signal:AbortSignal.timeout(30000)});
  if (response.status === 401 || response.status === 403 || response.redirected)
    throw Error('Revisa tu acceso y vuelve a abrir el panel.');
  if (!response.ok) throw Error('Error HTTP ' + response.status + '. Vuelve a intentarlo.');
  return response.json();
}
function showSample() {
  load(examples.digits[digit][variant], 'Muestra ' + 'ABC'[variant], digit);
}
request('/assets/examples.json').then(data => {
  examples = data;
  examples.digits.forEach((_, i) => button($('digits'), i, () => {digit=i; showSample();}));
  Array.from('ABC').forEach((v, i) => button($('variants'), v, () => {variant=i; showSample();}));
  $('original').disabled = false;
  $('original').onclick = () => {
    digit = 7;
    variant = 0;
    load(examples.original, 'Ejemplo original', 7);
  };
  if (!revision) $('original').click();
}).catch(() => {
  $('digits').textContent = 'No se cargaron las muestras. Puedes dibujar a mano.';
  if (!revision) reset('Dibujo libre');
});

function online(version) {
  $('version').textContent = version;
  $('health').className = 'ok';
  $('health').textContent = '● En línea';
}
request('/health').then(data => online(data.model_version)).catch(() => {
  if (!$('health').className) $('health').textContent = 'Sin confirmar';
});

$('run').onclick = async () => {
  const drawing = revision;
  busy = $('run').disabled = true;
  $('message').textContent = 'Reconociendo…';
  $('answer').textContent = $('time').textContent = '–';
  const start = performance.now();
  try {
    const data = await request('/predict', {
      method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({pixels})
    });
    online(data.model_version);
    if (drawing !== revision) return;
    $('answer').textContent = data.predicted_digit;
    $('time').textContent = Math.round(performance.now()-start) + ' ms';
    const expected = $('expected').textContent;
    $('message').textContent = expected === '–' ? 'Dígito reconocido' :
      String(data.predicted_digit) === expected ? 'Coincide con la etiqueta' : 'Difiere de la etiqueta';
  } catch (error) {
    $('health').className = '';
    $('health').textContent = 'Revisar conexión';
    if (drawing === revision) $('message').textContent = error.name === 'Error'
      ? error.message : 'No se pudo consultar el modelo. Vuelve a intentarlo.';
  } finally {
    busy = false;
    $('run').disabled = !pixels.some(Boolean);
  }
};
