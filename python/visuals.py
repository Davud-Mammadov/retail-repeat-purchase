"""Regenerate the entire README gallery from aggregate exports."""
import csv
from datetime import date, timedelta
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
mpl.rcParams.update({'svg.hashsalt': 'repeat', 'font.family': 'DejaVu Sans'})
ink, muted, teal, lime, paper = '#102C39', '#496473', '#006D68', '#C2F282', '#F3F7F6'


def read(name):
    with (ROOT / f'reports/{name}.csv').open() as f:
        return list(csv.DictReader(f))


def canvas(height, color=paper):
    global fig, ax
    fig = plt.figure(figsize=(12, height / 100), dpi=100, facecolor=color)
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 1200), ylim=(height, 0))
    ax.axis('off')


def label(x, y, text, size=15, color=ink, bold=False, align='left'):
    ax.text(x, y, text, fontsize=size, color=color, weight='bold' if bold else 'normal',
            va='center', ha=align)


def box(x, y, w, h, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=9',
                               facecolor=color, linewidth=0))


def save(name):
    fig.savefig(ROOT / f'visuals/{name}.svg', metadata={'Date': None})
    plt.close(fig)


timing = {int(r['days']): r for r in read('timing')}
segments = read('segments')
follow = read('followup')[0]
quality = {r['check']: int(r['rows']) for r in read('quality')}
cohorts = read('cohorts')
cutoff = date.fromisoformat(read('coverage')[0]['observed_through']) - timedelta(days=90)
eligible = int(timing[90]['eligible'])
buyers = int(timing[90]['buyers'])
early = int(timing[30]['buyers'])
late = buyers - early
audience = sum(int(r['inactive30']) for r in segments if int(r['audience_rank']) <= 2)
gross, top = float(follow['gross_gbp']), float(follow['top_gbp'])
top_n = int(follow['top_n'])
track, mint, amber = '#DFEAE7', '#D9F3E6', '#F4BD66'

canvas(235, ink)
label(46, 48, 'RETAIL   /   CUSTOMER RETENTION                                   2010 – 2011', 13, lime, True)
label(42, 116, 'The second purchase', 37, 'white', True)
label(46, 183, 'Who returns within 90 days, and when should CRM follow up?', 16, 'white')
for i, row in enumerate(timing.values()):
    h = float(row['pct']) / float(timing[90]['pct']) * 145
    box(825 + i * 47, 187 - h, 32, h, lime if i == 6 else '#348B84')
save('cover')

canvas(135)
for i, (title, sub) in enumerate([('UCI', 'Workbook'), ('Pandas', 'Clean & split'),
                                  ('SQL Server', 'Model & query'), ('CSV', 'Check totals'),
                                  ('SVG', 'Publish')]):
    x = 128 + 236 * i
    label(x, 24, f'0{i + 1}', 11, teal, True, 'center')
    label(x, 62, title, 17, ink, True, 'center')
    label(x, 101, sub, 14, muted, False, 'center')
    if i < 4:
        label(x + 118, 62, '→', 22, teal, False, 'center')
save('pipeline')

canvas(165, ink)
for i, (field, text) in enumerate([('eligible', 'Eligible customers'), ('buyers', 'Repeat buyers'),
                                   ('pct', '90-day repeat rate')]):
    value = timing[90][field]
    label(50 + i * 395, 62, value + '%' if field == 'pct' else f'{int(value):,}', 32, lime, True)
    label(50 + i * 395, 121, text, 16, 'white')
save('kpi')

canvas(603)
label(43, 45, 'Executive dashboard', 23, ink, True)
label(1155, 45, 'UK ONLINE RETAIL    /    DAYS 1–90', 13, teal, True, 'right')
for i, (title, value) in enumerate([
    ('Eligible buyers', f'{eligible:,}'), ('Repeat buyers', f'{buyers:,}'),
    ('Repeat rate', timing[90]['pct'] + '%'), ('Repeat value', f'£{gross/1e6:.3f}m')]):
    x = 40 + i * 283
    box(x, 88, 270, 132, ink if i == 2 else 'white')
    label(x + 20, 124, title, 15, 'white' if i == 2 else muted)
    label(x + 18, 179, value, 26, lime if i == 2 else ink, True)

box(40, 238, 1119, 193, 'white')
label(65, 277, 'When did repeat buyers come back?', 18, ink, True)
x = 66
for count, period, color in [(early, 'Days 1–30', teal), (late, 'Days 31–90', ink)]:
    width = 1066 * count / buyers
    ax.barh(337, width, height=53, left=x, color=color)
    label(x + 18, 337, f'{period}     {count:,} buyers', 15, 'white', True)
    label(x + width - 18, 337, f'{count/buyers:.1%}', 16, lime, True, 'right')
    x += width
label(66, 399, f'Of {eligible-early:,} buyers still inactive after day 30, {late/(eligible-early):.2%} returned by day 90.', 15, muted)
for x, value, heading, caption in [
    (40, f'{audience:,}', 'Potential test audience', '6–30 products, inactive at day 30'),
    (606, f'{top/gross:.2%}', 'Share of repeat value', f'Top {top_n} repeat buyers by spend')]:
    box(x, 450, 553, 115, mint)
    label(x + 19, 508, value, 21, teal, True)
    label(x + 168, 489, heading, 15, ink, True)
    label(x + 168, 529, caption, 13, muted)
save('dashboard')

canvas(310)
for i, (name, fields) in enumerate([
    ('Customer', ['PK   customer_id']), ('Invoice', ['PK   invoice_no', 'FK   customer_id',
     'purchase_date', 'country']), ('Item', ['PK   row_no', 'FK   invoice_no', 'sku', 'units', 'price'])]):
    x = 30 + i * 425
    box(x, 22, 290, 266, 'white')
    label(x + 24, 60, name, 19, teal, True)
    for j, field in enumerate(fields):
        label(x + 24, 110 + j * 35, field)
    if i < 2:
        label(x + 357, 145, '1 → N', 17, teal, True, 'center')
save('model')


def chart(title, subtitle, height=475):
    canvas(height)
    label(44, 46, title, 21, ink, True)
    label(45, 91, subtitle, 14, muted)


chart('When do buyers come back?', 'Cumulative share of eligible customers with a second purchase day')
plot = fig.add_axes([.10, .18, .83, .53], facecolor=paper)
days = list(timing)
rates = [float(timing[d]['pct']) for d in days]
plot.plot(days, rates, color=teal, linewidth=3, marker='o', markersize=9)
plot.set(xticks=days, xlim=(4, 94), ylim=(0, max(rates) + 9))
plot.yaxis.set_major_formatter(mpl.ticker.PercentFormatter(100, decimals=0))
plot.grid(axis='y', color='#D6E2E0')
plot.spines[:].set_visible(False)
plot.tick_params(length=0, pad=9, labelsize=13, colors=muted)
for d, rate in zip(days, rates):
    plot.annotate(f'{rate:.1f}%', (d, rate), xytext=(0, 14), textcoords='offset points',
                  ha='center', size=13, weight='bold', color=teal)
label(600, 449, 'Days since first observed purchase', 13, muted, align='center')
save('timing')

chart('Repeat buying by first-day basket breadth', 'Distinct product codes  /  90-day repeat rate  /  group size')
for i, row in enumerate(segments):
    y = 163 + i * 82
    rate = float(row['pct'])
    label(45, y, row['band'], 16, ink, True)
    box(175, y - 18, 695, 36, '#E1EAE8')
    box(175, y - 18, 695 * rate / 100, 36, teal)
    label(902, y, f'{rate:.2f}%', 16, teal, True)
    label(1150, y, f"n = {int(row['customers']):,}", 14, muted, align='right')
save('segments')

chart('Repeat rate by entry cohort', 'First observed purchase month   /   Share returning within 90 days', 715)
baseline = float(timing[90]['pct'])
scale = 10
label(45, 145, 'Entry', 13, muted, True)
label(283, 145, 'Buyers', 13, muted, True, 'right')
label(331, 145, '0%', 13, muted)
label(331 + baseline * scale, 145, f'Overall  {baseline:.2f}%', 13, teal, True, 'center')
label(1148, 145, 'Repeat rate', 13, muted, True, 'right')
for i, r in enumerate(cohorts):
    month = date.fromisoformat(r['cohort'])
    partial = month.replace(day=1) == cutoff.replace(day=1)
    y = 192 + i * 46
    rate = float(r['pct'])
    label(45, y, month.strftime('%b %Y') + (' *' if partial else ''), 14, ink, True)
    label(283, y, r['customers'], 14, muted, align='right')
    ax.barh(y, rate * scale, left=331, height=25, color=amber if partial else teal)
    label(1148, y, f'{rate:.2f}%', 15, ink, True, 'right')
ax.vlines(331 + baseline * scale, 170, y + 20, colors=ink, linestyles='--', linewidth=1.8)
label(45, 667, f'* Entry through {cutoff:%d %B %Y} only. Every included buyer has 90 days of follow-up.', 14, muted)
save('cohorts')

chart('Who accounts for repeat purchase value?',
      'Repeat buyers ranked by total gross purchases on days 1–90', 383)
for i, (title, fraction, values) in enumerate([
    ('Buyers', top_n / buyers, (f'{top_n:,}', f'{buyers-top_n:,}')),
    ('Gross value', top / gross, (f'£{top:,.2f}', f'£{gross-top:,.2f}'))]):
    y = 159 + i * 77
    label(44, y, title, 15, ink, True)
    ax.barh(y, 938, height=49, left=214, color=track)
    ax.barh(y, 938 * fraction, height=49, left=214, color=teal)
    label(227, y, f'{fraction:.2%}', 13, 'white', True)
    label(1139, y, f'{1-fraction:.2%}', 13, ink, True, 'right')
    for j, value in enumerate(values):
        label(70 + j * 551 + i * 207, 325, value + (' buyers' if i == 0 else ''), 15, ink, True)
for j, (title, color) in enumerate([('Highest spending group', teal), ('Other repeat buyers', track)]):
    x = 44 + j * 551
    ax.scatter(x + 8, 291, s=125, color=color)
    label(x + 26, 291, title, 14, muted)
save('concentration')

chart('Data cleaning funnel', 'Invoice lines remaining after each sequential filter', 443)
remaining = quality['source']
for i, (title, key) in enumerate([('Source workbook', None), ('Known customer', 'missing_id'),
                                 ('Positive sale', 'cancel_or_nonpositive'),
                                 ('Product code match', 'outside_product_pattern')]):
    removed = quality[key] if key else 0
    remaining -= removed
    width = 535 * remaining / quality['source']
    y = 155 + 65 * i
    label(45, y, title, 15, ink, True)
    ax.barh(y, width, height=51, left=595-width/2, color=ink if i == 3 else teal)
    label(595, y, f'{remaining:,}', 16, 'white', True, 'center')
    label(1150, y, f'−{removed:,} rows' if i else 'Starting rows', 15, muted, align='right')
assert remaining == quality['retained']
label(45, 406, f'{remaining/quality["source"]:.2%} retained   •   Possible duplicate rows kept for sensitivity analysis', 14, teal, True)
save('cleaning')

chart('Potential audience for a day-31 reminder',
      'Buyers without a second purchase day by day 30, grouped by distinct first-day products', 480)
label(45, 146, 'Products', 13, muted, True)
label(203, 146, 'Inactive buyers', 13, muted, True)
label(1150, 146, 'Returned on days 31–90', 13, muted, True, 'right')
for i, r in enumerate(segments):
    y = 196 + 61 * i
    count = int(r['inactive30'])
    label(45, y, r['band'], 15, ink, True)
    ax.barh(y, count * .60, height=35, left=203, color=teal if int(r['audience_rank']) <= 2 else '#92B9B4')
    label(220 + count * .60, y, f'{count:,}', 15, ink, True)
    label(1150, y, f"{r['later_buyers']}    /    {r['later_pct']}%", 15, ink, True, 'right')
label(45, 444, f'The two largest groups together contain {audience:,} potential participants before consent checks.', 14, teal, True)
save('audience')
