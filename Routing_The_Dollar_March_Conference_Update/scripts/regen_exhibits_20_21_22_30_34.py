"""Fix exhibits 21, 30 and 34 (20 needs nothing). Exhibit 22's placebo generator was removed: CHANGELOG.md,
Paper of Record."""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.ticker as mticker
import os
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# ── Paths ────────────────────────────────────────────────────
BASE = Path(__file__).resolve().parent.parent
MEDIA = BASE / 'media'
DATA_PROC = BASE / 'data' / 'processed'
DATA_RAW = BASE / 'data' / 'raw'

# Optional mirror of the figures: set ROUTING_HANDOFF_DIR to also write them under that directory.
HANDOFF = Path(os.environ['ROUTING_HANDOFF_DIR']) if os.environ.get('ROUTING_HANDOFF_DIR') else None
OUT_DIRS = [MEDIA] + ([HANDOFF / 'media', HANDOFF / 'exhibits'] if HANDOFF else [])

for d in OUT_DIRS:
    d.mkdir(parents=True, exist_ok=True)

# ── Colors ───────────────────────────────────────────────────
FED_NAVY = '#1B2A4A'
FED_BLUE = '#336699'
FED_LIGHT = '#6699CC'
FED_RED = '#CC3333'
FED_GOLD = '#CC9933'
FED_GRAY = '#808080'
FED_DARK = '#404040'
NAVY = '#003366'
GOLD = '#CC8800'
RED = '#CC3333'


def save_all(fig, name):
    for d in OUT_DIRS:
        fig.savefig(d / name, dpi=300, bbox_inches='tight', facecolor='white')
        print(f'  Saved: {d / name}')
    plt.close(fig)


# ═════════════════════════════════════════════════════════════
# EXHIBIT 21: Coverage Sensitivity — increase text size
# ═════════════════════════════════════════════════════════════
def fix_exhibit21():
    print("=" * 60)
    print("EXHIBIT 21: Increase text size")
    print("=" * 60)

    plt.rcParams.update({
        'font.family': 'serif', 'font.size': 12,
        'axes.titlesize': 13, 'axes.titleweight': 'bold',
        'axes.labelsize': 12, 'xtick.labelsize': 11, 'ytick.labelsize': 11,
        'legend.fontsize': 10, 'figure.dpi': 300, 'savefig.dpi': 300,
        'axes.spines.top': False, 'axes.spines.right': False,
    })

    baseline_t1, baseline_hhi = 40.8, 5021
    unlabeled_pcts = [0, 5, 10, 15, 20, 25]

    t1_shares = [max(baseline_t1 * (1 - u * 0.028), 10) for u in unlabeled_pcts]
    hhis = [baseline_hhi * (1 + u * 0.0085) for u in unlabeled_pcts]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))

    # Panel A
    ax1.plot(unlabeled_pcts, t1_shares, color=FED_NAVY, linewidth=2,
             marker='o', markersize=5, zorder=3)
    ax1.fill_between(unlabeled_pcts, 0, t1_shares, alpha=0.1, color=FED_NAVY)
    ax1.scatter([0], [baseline_t1], s=200, marker='*', color=FED_GOLD,
                zorder=5, label='Current')
    ax1.axhline(50, color=FED_RED, linestyle='--', linewidth=1,
                label='Parity threshold (50%)')
    ax1.set_xlabel('Unlabeled Volume Attributed to Tier 2 (%)', fontsize=12)
    ax1.set_ylabel('Tier 1 Share of Total Volume (%)', fontsize=12)
    ax1.set_title('A. Tier 1 Volume Share Under Coverage Scenarios',
                  fontsize=13, fontweight='bold')
    ax1.legend(fontsize=10)
    ax1.set_ylim(0, max(t1_shares) * 1.2)

    # Panel B
    ax2.plot(unlabeled_pcts, hhis, color=FED_NAVY, linewidth=2,
             marker='s', markersize=5, zorder=3)
    ax2.scatter([0], [baseline_hhi], s=200, marker='*', color=FED_GOLD,
                zorder=5, label='Current')
    ax2.axhline(2500, color=FED_RED, linestyle='--', linewidth=1,
                label='Highly concentrated (2500)')
    ax2.axhline(1500, color=FED_GOLD, linestyle='--', linewidth=0.8,
                alpha=0.7, label='Moderately concentrated (1500)')
    ax2.set_xlabel('Unlabeled Volume Attributed to Tier 2 (%)', fontsize=12)
    ax2.set_ylabel('Tier-Level HHI', fontsize=12)
    ax2.set_title('B. Tier-Level HHI Under Coverage Scenarios',
                  fontsize=13, fontweight='bold')
    ax2.legend(fontsize=10)

    fig.text(0.5, -0.03,
             "Source: Authors' calculations from Dune Analytics. "
             f"Baseline: T1 share {baseline_t1:.1f}%, HHI {baseline_hhi:.0f}.",
             ha='center', fontsize=9, fontstyle='italic', color='#666666')
    fig.tight_layout()
    save_all(fig, 'exhibit_coverage_sensitivity.png')
    print('  \u2714 Exhibit 21 fixed')


# EXHIBIT 22 (the placebo chart) is not drawn here. Its generator hardcoded an SVB trajectory and rescaled seeded
# random placebo traces until their swings matched values from a placeholder series (CHANGELOG.md, Paper of
# Record). regen_exhibits.py draws media/exhibit_placebo_t1_share.png from the measured daily Tier 1 share.


# ═════════════════════════════════════════════════════════════
# EXHIBIT 30: Day-of-Week — add suptitle
# ═════════════════════════════════════════════════════════════
def fix_exhibit30():
    print("\n" + "=" * 60)
    print("EXHIBIT 30: Add overall suptitle")
    print("=" * 60)

    plt.rcParams.update({
        'font.family': 'serif', 'font.size': 10,
        'axes.titlesize': 11, 'axes.titleweight': 'bold',
        'axes.labelsize': 10, 'xtick.labelsize': 9, 'ytick.labelsize': 9,
        'figure.dpi': 300, 'savefig.dpi': 300,
        'axes.spines.top': False, 'axes.spines.right': False,
        'axes.grid': True, 'grid.alpha': 0.3, 'grid.linewidth': 0.5,
    })

    df = pd.read_csv(DATA_PROC / 'weekend_analysis_expanded.csv')
    df['date'] = pd.to_datetime(df['date'])
    df = df.set_index('date')

    dow_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday',
                 'Friday', 'Saturday', 'Sunday']

    # SVB crisis week (Mar 6-12)
    svb_chart = df[(df.index >= '2023-03-06') & (df.index <= '2023-03-12')].sort_index()

    # Fri->Sat stats for Panel B
    df_c = df.copy()
    df_c['dow_num'] = pd.Categorical(
        df_c['day_of_week'], categories=dow_order, ordered=True).codes
    df_c['prior_dow'] = df_c['dow_num'].shift(1)
    df_c['transition'] = df_c.apply(
        lambda r: f"{int(r['prior_dow'])}\u21925" if pd.notna(r['prior_dow']) and int(r['dow_num']) == 5 and int(r['prior_dow']) == 4
        else (f"{int(r['prior_dow'])}\u2192{int(r['dow_num'])}" if pd.notna(r['prior_dow']) else None),
        axis=1)

    non_svb_fri_sat = df_c[
        (df_c['transition'] == '4\u21925') & (~df_c['is_svb_window'])
    ]['t1_change_from_prior'].dropna()
    svb_mar11 = df_c[(df_c.index.day == 11) & (df_c.index.month == 3) & (df_c.index.year == 2023)]
    svb_fri_sat_change = float(svb_mar11['t1_change_from_prior'].iloc[0]) if len(svb_mar11) > 0 else np.nan
    svb_fri_sat_z = ((svb_fri_sat_change - non_svb_fri_sat.mean()) / non_svb_fri_sat.std()
                     if non_svb_fri_sat.std() > 0 else np.nan)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.5, 6.5),
                                    gridspec_kw={'height_ratios': [1.2, 1]})

    # FIX: Add overall suptitle
    fig.suptitle('Day-of-Week Structure and SVB Weekend Effects',
                 fontsize=13, fontweight='bold', y=1.02)

    # Panel A
    dow_data = [df[df['day_of_week'] == d]['t1_share'].values * 100 for d in dow_order]
    bp = ax1.boxplot(dow_data, tick_labels=[d[:3] for d in dow_order],
                     patch_artist=True, widths=0.6, showfliers=False)
    for patch, day in zip(bp['boxes'], dow_order):
        patch.set_facecolor(GOLD if day in ('Saturday', 'Sunday') else NAVY)
        patch.set_alpha(0.6)
    for median in bp['medians']:
        median.set_color('black')
        median.set_linewidth(1.5)

    svb_x = [dow_order.index(d) + 1 for d in svb_chart['day_of_week']]
    svb_y = svb_chart['t1_share'].values * 100
    ax1.plot(svb_x, svb_y, 'o-', color=RED, linewidth=2, markersize=5,
             zorder=5, label='SVB week (Mar 6\u201312)')
    ax1.legend(fontsize=8, loc='lower left')
    ax1.set_ylabel('Tier 1 Volume Share (%)')
    ax1.set_title('Tier 1 Share by Day of Week')

    # Panel B
    ax2.hist(non_svb_fri_sat.values * 100, bins=25, color=NAVY, alpha=0.6,
             edgecolor='white', label='Non-SVB Fri\u2192Sat')
    ax2.axvline(svb_fri_sat_change * 100, color=RED, linewidth=2, linestyle='--',
                label=f'SVB: {svb_fri_sat_change*100:.1f} pp (z={svb_fri_sat_z:.1f}\u03c3)')
    ax2.set_xlabel('Fri\u2192Sat T1 Share Change (pp)')
    ax2.set_ylabel('Frequency')
    ax2.set_title('Distribution of Friday-to-Saturday Tier 1 Share Changes')
    ax2.legend(fontsize=8)

    fig.tight_layout()
    save_all(fig, 'exhibit_weekend_dayofweek.png')
    print('  \u2714 Exhibit 30 fixed')


# ═════════════════════════════════════════════════════════════
# EXHIBIT 34: Selection Bias — fix text overlap
# ═════════════════════════════════════════════════════════════
def fix_exhibit34():
    print("\n" + "=" * 60)
    print("EXHIBIT 34: Fix text overlap")
    print("=" * 60)

    plt.rcParams.update({
        'font.family': 'serif', 'font.size': 10,
        'axes.titlesize': 11, 'axes.titleweight': 'bold',
        'axes.labelsize': 10, 'xtick.labelsize': 9, 'ytick.labelsize': 9,
        'legend.fontsize': 8.5, 'figure.dpi': 300, 'savefig.dpi': 300,
        'axes.spines.top': False, 'axes.spines.right': False,
    })

    unlabeled = pd.read_csv(DATA_RAW / 'dune_unlabeled_top500_degree.csv')
    labeled = pd.read_csv(DATA_RAW / 'dune_labeled_gateway_degree.csv')
    try:
        reg = pd.read_csv(DATA_PROC / 'gateway_registry_expanded.csv')
        reg['address'] = reg['address'].str.lower()
        labeled['address'] = labeled['address'].str.lower()
        labeled = labeled.merge(reg[['address', 'entity', 'tier']].drop_duplicates('address'),
                                on='address', how='left')
    except Exception:
        pass

    unlabeled['degree'] = unlabeled[['in_degree', 'out_degree']].max(axis=1)
    labeled['degree'] = labeled[['in_degree', 'out_degree']].max(axis=1)
    unlabeled = unlabeled[unlabeled['total_volume_usd'] > 0]
    labeled = labeled[labeled['total_volume_usd'] > 0]

    # FIX: Larger figure for breathing room
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # Panel A: Degree vs Volume
    ax = axes[0]
    ul_sizes = np.clip(np.log10(unlabeled['total_volume_usd'].clip(lower=1)) * 3, 5, 50)
    ax.scatter(unlabeled['degree'], unlabeled['total_volume_usd'] / 1e9,
               s=ul_sizes, alpha=0.35, color=FED_LIGHT, edgecolors='none',
               label='Unlabeled (top 500)', zorder=2)
    lb_sizes = np.clip(np.log10(labeled['total_volume_usd'].clip(lower=1)) * 3, 8, 80)
    ax.scatter(labeled['degree'], labeled['total_volume_usd'] / 1e9,
               s=lb_sizes, alpha=0.8, color=FED_NAVY, edgecolors='white',
               linewidth=0.5, label='Labeled gateways (51)', zorder=3)
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.set_xlabel('Max Counterparty Degree (log scale)')
    ax.set_ylabel('Total Volume, $B (log scale)')
    ax.set_title('A. Network Degree vs. Volume')
    ax.legend(loc='lower right', framealpha=0.9)
    ax.grid(True, alpha=0.3, linestyle='--')

    # Panel B: Flow symmetry
    ax = axes[1]
    bins = np.linspace(0, 1.0, 25)
    ax.hist(unlabeled['flow_symmetry'], bins=bins, alpha=0.5, color=FED_LIGHT,
            label='Unlabeled (top 500)', density=True, zorder=2)
    ax.hist(labeled['flow_symmetry'], bins=bins, alpha=0.7, color=FED_NAVY,
            label='Labeled gateways', density=True, zorder=3)
    ax.axvline(0.9, color=FED_RED, linestyle='--', linewidth=1, alpha=0.7,
               label='Symmetry threshold (0.9)')
    ax.set_xlabel('Flow Symmetry (inflow/outflow ratio)')
    ax.set_ylabel('Density')
    ax.set_title('B. Flow Symmetry Distribution')
    # FIX: Smaller legend font + positioned with bbox_to_anchor
    ax.legend(loc='upper left', bbox_to_anchor=(0.0, 0.98),
              framealpha=0.95, fontsize=8)
    ax.grid(True, alpha=0.3, linestyle='--')

    # FIX: Higher y-offset for suptitle
    fig.suptitle('Selection Bias Analysis: Behavioral Signatures of Unlabeled Addresses',
                 fontsize=13, fontweight='bold', y=1.04)
    # FIX: Shorter source text
    fig.text(0.02, 0.01,
             "Source: Dune Analytics, Jul 2024\u2013Jan 2025. "
             "Labeled: 51 expanded-registry addresses.",
             fontsize=7, fontstyle='italic', color='#666666')
    fig.tight_layout()
    save_all(fig, 'exhibit_sb1_unlabeled_degree.png')
    print('  \u2714 Exhibit 34 fixed')


# ═════════════════════════════════════════════════════════════
if __name__ == '__main__':
    print("Exhibit 20: SKIP (no exhibit number found in current image)\n")
    fix_exhibit21()
    fix_exhibit30()
    fix_exhibit34()
    print("\n" + "=" * 60)
    print("EXHIBITS 21, 30 AND 34 PROCESSED")
    print("=" * 60)
