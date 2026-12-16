"""Regenerate the entire README gallery from aggregate exports."""
import csv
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
canvas(235, ink)
label(46, 49, 'CUSTOMER ANALYTICS     /     UK ONLINE RETAIL', 14, lime, True)
label(42, 118, 'The second purchase', 36, 'white', True)
label(46, 182, 'A 90-day study of repeat buying   •   2010–2011', 17, 'white')
for i, row in enumerate(timing.values()):
    h = float(row['pct']) / float(timing[90]['pct']) * 145
    box(825 + i * 47, 187 - h, 32, h, lime if i == 6 else '#348B84')
save('cover')

canvas(125)
for i, (title, sub) in enumerate([('UCI', 'Workbook'), ('Pandas', 'Clean & split'),
                                  ('SQL Server', 'Model & query'), ('CSV', 'Check totals'),
                                  ('SVG', 'Publish')]):
    x = 128 + 236 * i
    label(x, 43, title, 17, teal, True, 'center')
    label(x, 83, sub, 14, muted, False, 'center')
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


def chart(title, subtitle):
    canvas(475)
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
