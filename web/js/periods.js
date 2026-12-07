// /periods: Gaia DR4's verdict on the period VSX gives for any star (hunt H-0029). Asks the hosted service
// (/api/period), which reads the per-entry table of every judged VSX entry.
import { h, link } from './util.js';

const VERDICT_TEXT = {
  CONFIRMED: 'Gaia DR4 sees this period.',
  CONFIRMED_SECONDARY: 'Gaia DR4 sees this period, beside a stronger one.',
  CONTRADICTED: 'Gaia DR4 has a strong period of its own and nothing at this one.',
  MISIDENTIFIED: 'This period is on a neighbouring star within 5 arcsec, not on the star VSX points at.',
  NOT_SEEN: 'VSX lists a large amplitude; Gaia DR4 sees no variation at all.',
  ALIAS: 'Gaia DR4 disagrees, but its period is an alias of this one through its own sampling.',
  INSTRUMENTAL: "Gaia DR4's strongest period here is one of Gaia's own sampling frequencies.",
  INCONCLUSIVE: 'Between the thresholds: neither seen nor ruled out.',
  UNTESTABLE: 'Gaia DR4 cannot test this period (too few transits, too imprecise, too faint a signal, or out of range).',
};
const fmtP = (p) => (p == null || !isFinite(p) ? '—' : p < 1 ? `${p.toFixed(6)} d` : p < 100 ? `${p.toFixed(5)} d` : `${p.toFixed(2)} d`);

function entryCard(e) {
  const rows = [
    ['VSX period', fmtP(e.period_vsx)],
    e.period_dr4 != null ? ['Gaia DR4 period', `${fmtP(e.period_dr4)}${e.period_dr4_err ? ` ± ${e.period_dr4_err.toPrecision(2)}` : ''}`] : null,
    e.period_proposed != null ? ['Gaia DR4 strongest period', fmtP(e.period_proposed)] : null,
    e.daily_alias ? ['Daily alias', `VSX's frequency is DR4's ${e.daily_alias > 0 ? '+' : ''}${e.daily_alias} cycle${Math.abs(e.daily_alias) > 1 ? 's' : ''} per day: the classic ground-based alias`] : null,
    e.neigh_source_id && e.neigh_source_id !== '-1' ? ['Period found on', `Gaia DR4 ${e.neigh_source_id}`] : null,
    ['Type (VSX)', `${e.Type ?? ''}${e.type_class && e.type_class !== 'coherent' ? ` (${e.type_class}: not expected to hold a period for 66 months)` : ''}`],
    ['Gaia DR4 source', `${e.source_id} · G ${e.G != null ? e.G.toFixed(2) : '?'} · ${e.n} transits`],
    ['Named by', e.family],
  ].filter(Boolean);
  return h('div', { class: `period-card verdict-${(e.verdict || '').toLowerCase()}` },
    h('div', { class: 'period-head' },
      h('h3', null, e.Name),
      h('span', { class: 'period-verdict' }, e.verdict)),
    h('p', null, VERDICT_TEXT[e.verdict] ?? ''),
    h('dl', { class: 'period-facts' }, rows.map(([k, v]) => [h('dt', null, k), h('dd', null, v)])),
    h('p', { class: 'muted small' },
      h('a', { href: `https://www.aavso.org/vsx/index.php?view=detail.top&oid=${e.OID}`, target: '_blank', rel: 'noopener' }, 'VSX entry'),
      ' · ', `RA ${(+e.ra).toFixed(5)}, Dec ${(+e.dec).toFixed(5)}`));
}

export function renderPeriods(query = {}) {
  const out = h('div', { class: 'period-results', 'aria-live': 'polite' });
  const name = h('input', { type: 'search', name: 'name', placeholder: 'VSX name, e.g. LINEAR 7526955 or ASASSN-V J…', value: query.name ?? '', autocomplete: 'off' });
  const ra = h('input', { type: 'text', name: 'ra', placeholder: 'RA (deg)', inputmode: 'decimal', value: query.ra ?? '' });
  const dec = h('input', { type: 'text', name: 'dec', placeholder: 'Dec (deg)', inputmode: 'decimal', value: query.dec ?? '' });
  const meta = h('div', { class: 'period-meta' });

  async function run(params) {
    out.replaceChildren(h('p', { class: 'muted' }, 'Asking Gaia DR4…'));
    try {
      const r = await fetch(`/api/period?${new URLSearchParams(params)}`);
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || r.statusText);
      showMeta(d);
      if (!d.entries.length) {
        out.replaceChildren(h('p', null, d.note || 'No VSX entry with a period matches. Names are matched exactly (spacing and case ignored); try a position.'));
        return;
      }
      const more = d.matched > d.returned ? [h('p', { class: 'muted' }, `${d.returned} of ${d.matched} shown.`)] : [];
      out.replaceChildren(...d.entries.map(entryCard), ...more);
    } catch (err) {
      out.replaceChildren(h('p', { class: 'error' }, `Could not ask the observatory: ${err.message}`));
    }
  }
  function showMeta(d) {
    if (meta.childElementCount || !d.method) return;
    const m = d.method;
    const pc = (x) => (x == null ? '?' : `${(100 * x).toFixed(1)}%`);
    meta.append(
      h('p', null, d.headline),
      h('p', { class: 'muted small' },
        `How far to trust a verdict: planted wrong periods were confirmed ${pc(m.planted_wrong_periods_confirmed)} of the time and caught ${pc(m.planted_wrong_periods_caught)}; `,
        `ZTF, checked independently, sided with Gaia in ${pc(m.ztf_sides_with_dr4)} of ${m.ztf_decided} sampled contradictions; `,
        `noise stars were contradicted ${pc(m.noise_contradicted)} of the time.`),
      h('details', { class: 'muted small' }, h('summary', null, 'Read before quoting a verdict'),
        h('ul', null, (d.caveats || []).map((c) => h('li', null, c)))));
  }
  const form = h('form', { class: 'period-form', onsubmit: (e) => {
    e.preventDefault();
    const p = {};
    if (name.value.trim()) p.name = name.value.trim();
    if (ra.value.trim() && dec.value.trim()) { p.ra = ra.value.trim(); p.dec = dec.value.trim(); p.radius = '10'; }
    if (!Object.keys(p).length) return;
    history.replaceState(null, '', `${location.pathname}?${new URLSearchParams(p)}`);
    run(p);
  } }, name, h('span', { class: 'muted' }, 'or'), ra, dec, h('button', { type: 'submit' }, 'Check'));

  const view = h('article', { class: 'page periods' },
    h('header', { class: 'page-head' },
      h('p', { class: 'kicker' }, h('a', { href: link('hunt/H-0029') }, 'Hunt H-0029')),
      h('h1', null, 'Does Gaia agree with the catalogued period?'),
      h('p', { class: 'page-lede' }, "AAVSO's Variable Star Index lists 4.8 million stars with a period. Most were measured from the ground, by one survey, over a few seasons. Gaia DR4 watched every one of them from space for 66 months, with none of the ground's daily rhythms. Look up any star to see what Gaia says.")),
    form, meta, out,
    h('p', { class: 'muted small' }, 'Not reviewed by a professional astronomer, and nothing has been sent to VSX. ',
      h('a', { href: link('hunt/H-0029') }, 'How it was done, and how often the method itself is wrong'), '.'));
  if (query.name || (query.ra && query.dec)) run(query);
  return view;
}
