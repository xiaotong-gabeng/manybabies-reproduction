const get = id => document.getElementById(id);
const number = n => n.toLocaleString('en-US');
const fixed = n => n.toFixed(4);
const controls = document.querySelectorAll('button');
const rank = get('rank');
const position = n => 36 + 688*(n-.33)/.045;

function setup(data) {
  function update(mode) {
    const r = data[mode];
    const values = [
      ['Effect d<sub>z</sub>', fixed(r.d)], ['Groups', r.groups],
      ['Infants counted', number(r.counted)], ['With data', number(r.usable)]
    ];
    const note = mode === 'primary'
      ? 'The paper’s code counts every infant in a group for eligibility and weighting. Only infants with complete pairs contribute to its mean and standard deviation.'
      : 'This sensitivity check uses infants with complete pairs for eligibility and weighting too. Six groups fall below the ten-infant minimum.';
    get('summary').innerHTML = '<dl>' + values.map(([k,v]) =>
      '<div><dt>'+k+'</dt><dd>'+v+'</dd></div>').join('') + '</dl><p>'+note+'</p>';
    controls.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.mode === mode)));
  }
  controls.forEach(b => b.onclick = () => update(b.dataset.mode));
  update('primary');
  function draw() {
    const id = +rank.value-1;
    const ref = position(data.primary.d);
    const axes = [.33,.345,.36,.375].map(v =>
      '<text x="'+position(v)+'" y="146" text-anchor="middle">'+v.toFixed(3)+'</text>').join('');
    const points = data.omissions.map((v,i) =>
      '<circle cx="'+position(v)+'" cy="'+(110-i*1.5)+'" r="4.2"/>').join('');
    get('dots').innerHTML = '<svg viewBox="0 0 760 158" aria-hidden="true"><path d="M36 120H724 M'+ref+
      ' 6V120" stroke="#5145a8" stroke-width="2" stroke-dasharray="5 4"/><g fill="#00786a" opacity=".78">'+
      points+'</g><circle fill="#5042ae" stroke="white" stroke-width="2" r="10" cx="'+
      position(data.omissions[id])+'" cy="'+(110-id*1.5)+'"/><g fill="#242543" font-size="19">'+axes+'</g></svg>';
    get('detail').value = 'Rank '+(id+1)+' of 65  ·  d = '+fixed(data.omissions[id])+'  ·  Full fit = '+fixed(data.primary.d);
  }
  rank.oninput = draw;
  draw();
}
fetch('results.json').then(r=>r.json()).then(setup).catch(()=>{
  get('summary').textContent = 'Could not load results. See the linked report and data below.';
});
