(() => {
  const box = document.getElementById('som-cost');
  if (!box) return;
  const board = 'SBC-based System';
  const moduleSystem = 'SoM-based System';
  const field = (label, units = false) => `<label>${label}
    <input type="number" required min="${units ? 1 : 0}" step="${units ? 1 : 0.01}"
      inputmode="${units ? 'numeric' : 'decimal'}"></label>`;
  box.innerHTML = `
    <style>
      #som-cost {border:1px solid #8899aa80;border-radius:12px;padding:1rem;margin:1rem 0}
      #som-cost .pair {display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,13rem),1fr));gap:1rem;margin:1rem 0}
      #som-cost fieldset {min-width:0;margin:0;padding:0;border:none}
      #som-cost legend {font-size:1rem;font-weight:bold;border-left:5px solid #29998f;padding-left:.5rem}
      #som-cost fieldset+fieldset legend {border-color:#dc8432}
      #som-cost label {font-size:.92rem;display:block;margin-bottom:.5rem}
      #som-cost input {display:block;width:100%;padding:.4rem;border:1px solid #8494a4;border-radius:5px;background:transparent;color:inherit;font-size:1rem}
      #som-cost button {background:transparent;color:inherit;border:1px solid #8494a4;border-radius:5px;padding:.3rem .8rem}
      #som-cost output {display:block;margin-top:1rem;font-variant-numeric:tabular-nums;overflow-wrap:anywhere;white-space:pre-line}
      #som-cost svg {display:block;width:100%;max-width:580px;margin:auto}
    </style>
    ${field('Expected shipped units', true)}
    <div class="pair">${[board,moduleSystem].map(name => `
      <fieldset><legend>${name}</legend>${field('Fixed cost')}${field('Cost per shipped unit')}</fieldset>`).join('')}
    </div>
    <button type="button">Clear inputs</button>
    <output aria-live="polite"></output><div class="plot"></div>`;

  const inputs = [...box.querySelectorAll('input')];
  const result = box.querySelector('output');
  const plot = box.querySelector('.plot');
  const count = n => n.toLocaleString('en-US');
  const money = n => (n / 100).toLocaleString('en-US', {minimumFractionDigits:2, maximumFractionDigits:2});

  function update() {
    plot.replaceChildren();
    if (inputs.some(i => !i.validity.valid)) {
      result.textContent = inputs.some(i => !i.validity.valid && !i.validity.valueMissing)
        ? 'Use whole units above zero and nonnegative costs with up to two decimals.'
        : 'Complete all five fields to compare totals and see the cost curves.';
      return;
    }
    // Work in integer hundredths so a whole-unit tie stays exact.
    const [n, a, b, c, d] = inputs.map((i,k) => k ? Math.round(i.valueAsNumber * 100) : i.valueAsNumber);
    const sbc = a + b*n, som = c + d*n;
    if (![n,sbc,som].every(Number.isSafeInteger) || Math.max(sbc,som) > 1e14) {
      result.textContent = 'Values too large. Use a larger currency unit or a smaller volume.';
      return;
    }
    const lines = [`${board}: ${money(sbc)}\n${moduleSystem}: ${money(som)}`,
      sbc === som ? 'Equal total cost at this volume.' :
        `${sbc < som ? board : moduleSystem} saves ${money(Math.abs(sbc-som))} at ${count(n)} units.`];
    const cross = (c-a)/(b-d);
    const positive = Number.isFinite(cross) && cross > 0;
    if (positive) {
      const first = Math.floor(cross) + 1;
      const tie = Number.isInteger(cross) ? `Equal cost at ${count(cross)} units.` :
        `Crossover between ${count(first-1)} and ${count(first)} units.`;
      lines.push(`${tie} ${b > d ? moduleSystem : board} costs less from ${count(first)} units onward.`);
    } else {
      lines.push(a === c && b === d ? 'Equal costs at every volume.' : 'No crossover at positive volumes.');
    }
    result.textContent = lines.join('\n');

    const peak = Math.max(sbc,som);
    const y = v => 165 - 133*v/(peak || 1);
    const path = (fixed,total,color,dash) => `<path d="M24 ${y(fixed)} L332 ${y(total)}"
      fill="none" stroke="${color}" stroke-width="3" stroke-dasharray="${dash}"/>`;
    plot.innerHTML = `<svg viewBox="0 0 352 217" role="img" aria-label="Total costs from zero to ${n} shipped units. Solid line for ${board}, dashed for ${moduleSystem}.">
      <g fill="currentColor" font-size="12">
        <text x="24" y="19">Total cost · ${money(peak)}</text>
        <path stroke="currentColor" opacity=".5" fill="none" d="M24 32V165H332"/>
        <text x="18" y="169" text-anchor="end">0</text>
        <text x="24" y="182">0</text><text x="332" y="182" text-anchor="end">${count(n)} units</text>
        ${path(a,sbc,'#29998f','none')}${path(c,som,'#dc8432','6 4')}
        ${positive && cross <= n ? `<circle cx="${24+308*cross/n}" cy="${y(a+b*cross)}" r="4" />` : ''}
        <path stroke="#29998f" stroke-width="3" d="M24 202h28"/><text x="59" y="206">${board}</text>
        <path stroke="#dc8432" stroke-width="3" stroke-dasharray="6 4" d="M184 202h28"/>
        <text x="219" y="206">${moduleSystem}</text>
      </g></svg>`;
  }
  box.addEventListener('input', update);
  box.querySelector('button').onclick = () => {
    inputs.forEach(i => { i.value = ''; });
    update();
    inputs[0].focus();
  };
  update();
})();
