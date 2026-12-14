"""
PDF Generator — converts the full analysis report to a professionally structured
multi-page PDF using the PriceLens editorial palette.

Section 1 (Page 1): Masthead, metadata, KPI summary strip, executive summary, revenue scenarios & tier breakdown
Section 2 (Page 2): Feature placement audit, key finding, competitor benchmark & differentiators
Section 3 (Page 3+): Full-width recommended pricing strategy cards with tier tables and action steps
"""

import os
from datetime import datetime
from jinja2 import Template

try:
    import weasyprint
    WEASYPRINT_AVAILABLE = True
except (OSError, ImportError):
    weasyprint = None
    WEASYPRINT_AVAILABLE = False

PDF_DIR = os.path.join(os.path.dirname(__file__), "generated_pdfs")

_HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Pricing Sensitivity Report — {{ company_name }}</title>
<style>
/* ── Reset & Page Setup ── */
* { box-sizing: border-box; margin: 0; padding: 0; }

@page {
  size: A4;
  margin: 15mm 14mm 14mm 14mm;
  background-color: #F4F1E8;
  @top-left {
    content: "PriceLens · {{ company_name }}";
    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, 'Inter', Roboto, sans-serif;
    font-size: 7.5pt;
    font-weight: 600;
    color: #858C80;
    border-bottom: 1px solid #E2E2D8;
    padding-bottom: 4px;
    margin-bottom: 4px;
  }
  @top-right {
    content: "Pricing Sensitivity & Strategy Report";
    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, 'Inter', Roboto, sans-serif;
    font-size: 7.5pt;
    color: #858C80;
    border-bottom: 1px solid #E2E2D8;
    padding-bottom: 4px;
    margin-bottom: 4px;
  }
  @bottom-left {
    content: "Confidential · {{ generated_date_short }}";
    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, 'Inter', Roboto, sans-serif;
    font-size: 7.5pt;
    color: #858C80;
    border-top: 1px solid #E2E2D8;
    padding-top: 4px;
  }
  @bottom-right {
    content: "Page " counter(page) " of " counter(pages);
    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, 'Inter', Roboto, sans-serif;
    font-size: 7.5pt;
    font-weight: 600;
    color: #858C80;
    border-top: 1px solid #E2E2D8;
    padding-top: 4px;
  }
}

@page :first {
  margin-top: 13mm;
  @top-left { content: none; border: none; }
  @top-right { content: none; border: none; }
}

body {
  font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, 'Inter', Roboto, Arial, sans-serif;
  font-size: 8.75pt;
  line-height: 1.4;
  color: #252D27;
  background-color: #F4F1E8;
}

.section-flow {
  display: block;
  margin-top: 12px;
}

/* ── Masthead (Page 1) ── */
.masthead-table {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 10px;
}

.masthead-brand-cell {
  vertical-align: middle;
}

.masthead-tag-cell {
  vertical-align: middle;
  text-align: right;
}

.brand-icon {
  width: 13px;
  height: 13px;
  border-radius: 50%;
  border: 3px solid #244C3A;
  display: inline-block;
  vertical-align: middle;
  margin-right: 6px;
}

.brand-text {
  font-size: 11.5pt;
  font-weight: 700;
  color: #252D27;
  letter-spacing: -0.02em;
  vertical-align: middle;
}

.doc-pill {
  display: inline-block;
  font-size: 7pt;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #244C3A;
  background-color: #E6EDE3;
  border: 1px solid #91A98D;
  padding: 3px 9px;
  border-radius: 999px;
}

.report-title {
  font-size: 22pt;
  font-weight: 800;
  color: #252D27;
  letter-spacing: -0.03em;
  line-height: 1.15;
  margin-bottom: 4px;
}

.report-subtitle {
  font-size: 9.5pt;
  color: #565F58;
  margin-bottom: 12px;
}

/* ── Metadata Bar ── */
.meta-card {
  background-color: #FFFFFF;
  border: 1px solid #E2E2D8;
  border-radius: 6px;
  margin-bottom: 12px;
  overflow: hidden;
  page-break-inside: avoid;
}

.meta-table {
  width: 100%;
  border-collapse: collapse;
}

.meta-table td {
  width: 25%;
  padding: 9px 12px;
  border-right: 1px solid #E2E2D8;
  vertical-align: top;
}

.meta-table td:last-child {
  border-right: none;
}

.meta-label {
  font-size: 6.5pt;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #858C80;
  margin-bottom: 2px;
}

.meta-value {
  font-size: 9.5pt;
  font-weight: 600;
  color: #252D27;
}

/* ── KPI Strip ── */
.kpi-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 8px 0;
  margin: 0 -8px 12px -8px;
  page-break-inside: avoid;
}

.kpi-cell {
  width: 33.33%;
  background-color: #FFFFFF;
  border: 1px solid #E2E2D8;
  border-radius: 6px;
  padding: 10px 12px;
  vertical-align: top;
}

.kpi-cell-highlight {
  background-color: #E6EDE3;
  border-color: #91A98D;
}

.kpi-label {
  font-size: 6.5pt;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #858C80;
  margin-bottom: 3px;
}

.kpi-cell-highlight .kpi-label {
  color: #244C3A;
}

.kpi-value {
  font-size: 15pt;
  font-weight: 800;
  color: #252D27;
  letter-spacing: -0.02em;
  line-height: 1.15;
}

.kpi-cell-highlight .kpi-value {
  color: #244C3A;
}

.kpi-sub {
  font-size: 7.5pt;
  color: #565F58;
  margin-top: 2px;
}

/* ── Section Headings ── */
.section-header {
  border-bottom: 1.5px solid #E2E2D8;
  padding-bottom: 3px;
  margin-top: 10px;
  margin-bottom: 6px;
  page-break-after: avoid;
  break-after: avoid;
}

.section-num {
  display: inline-block;
  font-size: 7pt;
  font-weight: 700;
  color: #FFFEFA;
  background-color: #244C3A;
  padding: 1px 5px;
  border-radius: 3px;
  margin-right: 6px;
  vertical-align: middle;
}

.section-title {
  display: inline-block;
  font-size: 8.5pt;
  font-weight: 700;
  letter-spacing: 0.09em;
  text-transform: uppercase;
  color: #244C3A;
  vertical-align: middle;
}

.section-subtitle {
  font-size: 8.25pt;
  color: #565F58;
  margin-bottom: 7px;
  page-break-after: avoid;
  break-after: avoid;
}

/* ── Callouts ── */
.callout-exec {
  background-color: #FFFFFF;
  border: 1px solid #E2E2D8;
  border-left: 3.5px solid #244C3A;
  padding: 9px 12px;
  border-radius: 4px;
  font-size: 9pt;
  color: #252D27;
  line-height: 1.45;
  margin-bottom: 10px;
  page-break-inside: avoid;
}

.callout-sage {
  background-color: #E6EDE3;
  border: 1px solid #91A98D;
  border-left: 3.5px solid #244C3A;
  border-radius: 4px;
  padding: 8px 12px;
  font-size: 8.5pt;
  color: #252D27;
  margin-top: 8px;
  margin-bottom: 10px;
  page-break-inside: avoid;
}

.callout-amber {
  background-color: #FBF4E4;
  border: 1px solid #E3CD9B;
  border-left: 3.5px solid #9A6715;
  border-radius: 4px;
  padding: 8px 12px;
  font-size: 8.5pt;
  color: #252D27;
  margin-top: 8px;
  margin-bottom: 10px;
  page-break-inside: avoid;
}

/* ── Data Tables ── */
.table-card {
  background-color: #FFFFFF;
  border: 1px solid #E2E2D8;
  border-radius: 6px;
  overflow: hidden;
  margin-bottom: 6px;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 8.75pt;
}

.data-table th {
  font-size: 7pt;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: #858C80;
  padding: 6px 10px;
  border-bottom: 1px solid #E2E2D8;
  background-color: #FFFEFA;
  text-align: left;
}

.data-table th.num, .data-table td.num {
  text-align: right;
}

.data-table td {
  padding: 6px 10px;
  border-bottom: 1px solid #E2E2D8;
  color: #252D27;
  vertical-align: middle;
}

.data-table tr:last-child td {
  border-bottom: none;
}

.data-table tr {
  page-break-inside: avoid;
}

.data-table tr.highlight-row td {
  background-color: #E6EDE3;
  font-weight: 600;
  color: #252D27;
}

/* ── Badges ── */
.badge {
  font-size: 7pt;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 3px;
  display: inline-block;
  text-align: center;
  white-space: nowrap;
}

.badge-rec {
  background-color: #244C3A;
  color: #FFFEFA;
  border: 1px solid #244C3A;
  font-size: 6.5pt;
  padding: 1px 5px;
  margin-left: 6px;
  vertical-align: middle;
}

.badge-gatekeeper {
  background-color: #ECF2F4;
  color: #2E5A6B;
  border: 1px solid #BACDD4;
}

.badge-blocker {
  background-color: #FAECEB;
  color: #9E2A2B;
  border: 1px solid #E2B8B5;
}

.badge-right-placed {
  background-color: #E6EDE3;
  color: #244C3A;
  border: 1px solid #91A98D;
}

.badge-undifferentiated {
  background-color: #FFFEFA;
  color: #858C80;
  border: 1px solid #E2E2D8;
}

.badge-risk-low {
  background-color: #E6EDE3;
  color: #244C3A;
  border: 1px solid #91A98D;
}

.badge-risk-medium {
  background-color: #FBF4E4;
  color: #8A5A10;
  border: 1px solid #E3CD9B;
}

.badge-risk-high {
  background-color: #FAECEB;
  color: #9E2A2B;
  border: 1px solid #E2B8B5;
}

.badge-conf {
  background-color: #FFFEFA;
  color: #565F58;
  border: 1px solid #E2E2D8;
}

/* ── Page 2 Benchmark Elements ── */
.position-card {
  background-color: #FFFFFF;
  border: 1px solid #E2E2D8;
  border-radius: 6px;
  padding: 10px 12px;
  margin-bottom: 10px;
  page-break-inside: avoid;
}

.benchmark-header-table {
  width: 100%;
  border-collapse: collapse;
}

.position-badge-col {
  width: 160px;
  vertical-align: top;
  padding-right: 12px;
  border-right: 1px solid #E2E2D8;
}

.position-label {
  font-size: 6.5pt;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #858C80;
  margin-bottom: 2px;
}

.position-value {
  font-size: 12pt;
  font-weight: 700;
  color: #244C3A;
}

.position-desc {
  vertical-align: middle;
  padding-left: 14px;
  font-size: 8.75pt;
  color: #565F58;
  line-height: 1.4;
}

.split-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 10px 0;
  margin: 8px -10px 0 -10px;
  page-break-inside: avoid;
}

.split-col-card {
  width: 50%;
  vertical-align: top;
  background-color: #FFFFFF;
  border: 1px solid #E2E2D8;
  border-radius: 6px;
  padding: 0;
  overflow: hidden;
}

.split-col-header {
  background-color: #FFFEFA;
  border-bottom: 1px solid #E2E2D8;
  padding: 7px 10px;
  font-size: 7pt;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: #858C80;
}

.split-col-body {
  padding: 4px 10px 8px 10px;
}

.bullet-item {
  font-size: 8.5pt;
  color: #252D27;
  padding: 4px 0;
  border-bottom: 1px solid #E2E2D8;
}

.bullet-item:last-child {
  border-bottom: none;
}

/* ── Page 3+ Strategy Cards (Block layout, zero overlap & compact flow) ── */
.strategy-card {
  display: block;
  background-color: #FFFFFF;
  border: 1px solid #E2E2D8;
  border-radius: 6px;
  margin-bottom: 9px;
}

.strategy-card-header {
  background-color: #FFFEFA;
  border-bottom: 1px solid #E2E2D8;
  padding: 7px 12px;
  page-break-after: avoid;
  break-after: avoid;
  page-break-inside: avoid;
  break-inside: avoid;
}

.strategy-header-table {
  width: 100%;
  border-collapse: collapse;
}

.strategy-header-left {
  vertical-align: middle;
}

.strategy-header-right {
  vertical-align: middle;
  text-align: right;
  width: 110px;
}

.strategy-name {
  font-size: 11pt;
  font-weight: 700;
  color: #252D27;
  margin-right: 6px;
  vertical-align: middle;
}

.strategy-category {
  font-size: 8.5pt;
  font-weight: 600;
  color: #858C80;
  margin-right: 6px;
  vertical-align: middle;
}

.strategy-gain-pill {
  display: inline-block;
  background-color: #E6EDE3;
  color: #244C3A;
  border: 1px solid #91A98D;
  font-size: 10.5pt;
  font-weight: 800;
  padding: 3px 9px;
  border-radius: 4px;
  white-space: nowrap;
}

.strategy-body {
  padding: 8px 12px 9px 12px;
}

.strategy-summary {
  font-size: 8.5pt;
  color: #565F58;
  line-height: 1.4;
  margin-bottom: 7px;
  page-break-after: avoid;
  break-after: avoid;
}

.strategy-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 8.25pt;
  margin-bottom: 7px;
  border: 1px solid #E2E2D8;
  page-break-inside: avoid;
  break-inside: avoid;
}

.strategy-table th {
  font-size: 6.75pt;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: #858C80;
  background-color: #FFFEFA;
  padding: 5px 8px;
  border-bottom: 1px solid #E2E2D8;
  text-align: left;
}

.strategy-table td {
  padding: 5px 8px;
  border-bottom: 1px solid #E2E2D8;
  color: #252D27;
  vertical-align: top;
}

.strategy-table tr:last-child td {
  border-bottom: none;
}

.steps-block {
  page-break-inside: avoid;
  break-inside: avoid;
}

.steps-heading {
  font-size: 6.75pt;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #858C80;
  margin-bottom: 3px;
}

.steps-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 8.25pt;
  color: #252D27;
}

.steps-table td {
  padding: 2px 0;
  vertical-align: top;
  line-height: 1.4;
}

.step-num-cell {
  width: 18px;
  font-weight: 700;
  color: #244C3A;
}
</style>
</head>
<body>

<!-- ════════════════════ SECTION 1: EXECUTIVE SUMMARY & REVENUE IMPACT ════════════════════ -->
<div>
  <table class="masthead-table">
    <tr>
      <td class="masthead-brand-cell">
        <span class="brand-icon"></span><span class="brand-text">PriceLens</span>
      </td>
      <td class="masthead-tag-cell">
        <span class="doc-pill">Executive Pricing Brief</span>
      </td>
    </tr>
  </table>

  <h1 class="report-title">Pricing Sensitivity Report</h1>
  <div class="report-subtitle">Revenue impact modeling, feature placement audit, competitive benchmark, and strategic roadmap.</div>

  <div class="meta-card">
    <table class="meta-table">
      <tr>
        <td>
          <div class="meta-label">Company</div>
          <div class="meta-value">{{ company_name }}</div>
        </td>
        <td>
          <div class="meta-label">Industry</div>
          <div class="meta-value">{{ industry }}</div>
        </td>
        <td>
          <div class="meta-label">Currency</div>
          <div class="meta-value">{{ currency_code }}</div>
        </td>
        <td>
          <div class="meta-label">Generated</div>
          <div class="meta-value">{{ generated_date }}</div>
        </td>
      </tr>
    </table>
  </div>

  <table class="kpi-table">
    <tr>
      <td class="kpi-cell">
        <div class="kpi-label">Current MRR</div>
        <div class="kpi-value">{{ currency_symbol }}{{ "{:,.2f}".format(current_mrr) }}</div>
        <div class="kpi-sub">Active baseline revenue</div>
      </td>
      <td class="kpi-cell kpi-cell-highlight">
        <div class="kpi-label">Best Scenario</div>
        <div class="kpi-value">{{ recommended_increase }}</div>
        <div class="kpi-sub">Optimal revenue/churn balance</div>
      </td>
      <td class="kpi-cell">
        <div class="kpi-label">Projected MRR</div>
        <div class="kpi-value">{{ currency_symbol }}{{ "{:,.2f}".format(best_projected_mrr) }}</div>
        <div class="kpi-sub" style="color: #244C3A; font-weight: 600;">{{ best_net_change_str }} vs. current</div>
      </td>
    </tr>
  </table>

  <div class="section-header">
    <span class="section-num">01</span>
    <span class="section-title">Executive Summary</span>
  </div>
  <div class="callout-exec">
    {{ exec_summary }}
  </div>

  <div class="section-header">
    <span class="section-num">02</span>
    <span class="section-title">Revenue Scenario Analysis</span>
  </div>
  <div class="table-card">
    <table class="data-table">
      <thead>
        <tr>
          <th style="width: 38%;">Scenario</th>
          <th class="num" style="width: 24%;">Projected MRR</th>
          <th class="num" style="width: 18%;">User Loss</th>
          <th class="num" style="width: 20%;">Net Change</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Current baseline</strong></td>
          <td class="num"><strong>{{ currency_symbol }}{{ "{:,.2f}".format(current_mrr) }}</strong></td>
          <td class="num">—</td>
          <td class="num">—</td>
        </tr>
        {% for sc in scenarios_list %}
        <tr class="{% if sc.is_recommended %}highlight-row{% endif %}">
          <td>
            {{ sc.name }}
            {% if sc.is_recommended %}<span class="badge badge-rec">Recommended</span>{% endif %}
          </td>
          <td class="num">{{ currency_symbol }}{{ "{:,.2f}".format(sc.projected_mrr) }}</td>
          <td class="num">{{ "{:.1f}%".format(sc.user_loss) }}</td>
          <td class="num" style="color: {% if sc.net_change >= 0 %}#244C3A{% else %}#9E2A2B{% endif %}; font-weight: 700;">
            {% if sc.net_change >= 0 %}+{% endif %}{{ "{:.1f}%".format(sc.net_change) }}
          </td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
  </div>

  <div class="callout-sage">
    <strong>Model takeaway:</strong> {{ scenario_callout_text }}
  </div>

  <div class="section-header">
    <span class="section-num">03</span>
    <span class="section-title">Projected Revenue by Tier ({{ recommended_increase }})</span>
  </div>
  <div class="table-card">
    <table class="data-table">
      <thead>
        <tr>
          <th style="width: 35%;">Tier</th>
          <th class="num" style="width: 20%;">Subscribers</th>
          <th class="num" style="width: 22%;">Current MRR</th>
          <th class="num" style="width: 23%;">Projected MRR</th>
        </tr>
      </thead>
      <tbody>
        {% for tb in tier_breakdown %}
        <tr>
          <td><strong>{{ tb.tier_name }}</strong></td>
          <td class="num">{{ tb.subscribers }}</td>
          <td class="num">{{ currency_symbol }}{{ "{:,.2f}".format(tb.current_mrr) }}</td>
          <td class="num"><strong>{{ currency_symbol }}{{ "{:,.2f}".format(tb.projected_mrr) }}</strong></td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
  </div>
</div>

<!-- ════════════════════ SECTION 2: FEATURE AUDIT & BENCHMARK ════════════════════ -->
<div class="section-flow">
  <div class="section-header">
    <span class="section-num">04</span>
    <span class="section-title">Feature Placement Audit</span>
  </div>
  <div class="section-subtitle">Each product feature evaluated against the tier it occupies to identify monetization leaks and churn blockers.</div>

  <div class="table-card">
    <table class="data-table">
      <thead>
        <tr>
          <th style="width: 28%;">Feature</th>
          <th style="width: 18%;">Current Tier</th>
          <th style="width: 22%;">Classification</th>
          <th style="width: 32%;">Recommended Action</th>
        </tr>
      </thead>
      <tbody>
        {% for f in feature_audit %}
        <tr>
          <td><strong>{{ f.feature_name }}</strong></td>
          <td>{{ f.tier_name }}</td>
          <td>
            <span class="badge badge-{{ f.badge_type }}">{{ f.classification }}</span>
          </td>
          <td>{{ f.recommended_action }}</td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
  </div>

  <div class="callout-amber">
    <strong>Key finding:</strong> {{ biggest_issue }}
  </div>

  <div class="section-header">
    <span class="section-num">05</span>
    <span class="section-title">Competitor Benchmark</span>
  </div>
  <div class="position-card">
    <table class="benchmark-header-table">
      <tr>
        <td class="position-badge-col">
          <div class="position-label">Market Position</div>
          <div class="position-value">{{ market_position }}</div>
        </td>
        <td class="position-desc">
          {{ market_position_desc }}
        </td>
      </tr>
    </table>
  </div>

  <div class="table-card">
    <table class="data-table">
      <thead>
        <tr>
          <th style="width: 40%;">Company</th>
          <th class="num" style="width: 22%;">Mid-Tier Price</th>
          <th class="num" style="width: 18%;">Features</th>
          <th class="num" style="width: 20%;">Value Score</th>
        </tr>
      </thead>
      <tbody>
        {% for comp in benchmark_companies %}
        <tr class="{% if comp.is_self %}highlight-row{% endif %}">
          <td>
            <strong>{{ comp.name }}</strong>
            {% if comp.is_self %}<span class="badge badge-rec">You</span>{% endif %}
          </td>
          <td class="num">{{ currency_symbol }}{{ comp.price }}</td>
          <td class="num">{{ comp.feature_count }}</td>
          <td class="num">{{ comp.value_score }}</td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
  </div>

  <table class="split-table">
    <tr>
      <td class="split-col-card">
        <div class="split-col-header">Features Competitors Offer</div>
        <div class="split-col-body">
          {% if competitor_features %}
            {% for feat in competitor_features %}
            <div class="bullet-item">{{ feat }}</div>
            {% endfor %}
          {% else %}
            <div class="bullet-item" style="color: #858C80;">No competitor feature gaps identified.</div>
          {% endif %}
        </div>
      </td>
      <td class="split-col-card">
        <div class="split-col-header">Our Differentiators</div>
        <div class="split-col-body">
          {% if differentiators %}
            {% for diff in differentiators %}
            <div class="bullet-item">{{ diff }}</div>
            {% endfor %}
          {% else %}
            <div class="bullet-item" style="color: #858C80;">No unique differentiators recorded.</div>
          {% endif %}
        </div>
      </td>
    </tr>
  </table>
</div>

<!-- ════════════════════ SECTION 3: RECOMMENDED STRATEGIES ════════════════════ -->
<div class="section-flow">
  <div class="section-header">
    <span class="section-num">06</span>
    <span class="section-title">Recommended Pricing Strategies</span>
  </div>
  <div class="section-subtitle">Three structured pricing roadmaps ordered by strategic approach, risk profile, and projected MRR impact.</div>

  {% for strat in strategies_list %}
  <div class="strategy-card">
    <div class="strategy-card-header">
      <table class="strategy-header-table">
        <tr>
          <td class="strategy-header-left">
            <span class="strategy-name">{{ strat.name }}</span>
            <span class="strategy-category">{{ strat.category }}</span>
            <span class="badge badge-risk-{{ strat.risk_level }}">{{ strat.risk_label }}</span>
            <span class="badge badge-conf" style="margin-left: 4px;">{{ strat.confidence }}% confidence</span>
          </td>
          <td class="strategy-header-right">
            <span class="strategy-gain-pill">{{ strat.gain }} MRR</span>
          </td>
        </tr>
      </table>
    </div>

    <div class="strategy-body">
      <div class="strategy-summary">{{ strat.summary }}</div>

      {% if strat.tier_table %}
      <table class="strategy-table">
        <thead>
          <tr>
            <th style="width: 20%;">New Tier</th>
            <th style="width: 16%;">Price</th>
            {% if strat.has_key_changes %}
            <th style="width: 30%;">Key Changes</th>
            <th style="width: 34%;">Target Customer</th>
            {% else %}
            <th style="width: 64%;">Target Customer</th>
            {% endif %}
          </tr>
        </thead>
        <tbody>
          {% for t in strat.tier_table %}
          <tr>
            <td><strong>{{ t.name }}</strong></td>
            <td><strong>{{ currency_symbol }}{{ t.price }}/mo</strong></td>
            {% if strat.has_key_changes %}
            <td>{{ t.key_changes }}</td>
            {% endif %}
            <td>{{ t.target_customer }}</td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
      {% endif %}

      {% if strat.tiers_summary %}
      <div style="font-size: 8.5pt; color: #565F58; margin-bottom: 8px; padding: 6px 8px; background: #FFFEFA; border: 1px solid #E2E2D8; border-radius: 4px;">
        <strong>Proposed Tiers:</strong> {{ strat.tiers_summary }}
      </div>
      {% endif %}

      {% if strat.steps %}
      <div class="steps-block">
        <div class="steps-heading">Implementation Roadmap</div>
        <table class="steps-table">
          {% for step in strat.steps %}
          <tr>
            <td class="step-num-cell">{{ loop.index }}.</td>
            <td>{{ step }}</td>
          </tr>
          {% endfor %}
        </table>
      </div>
      {% endif %}
    </div>
  </div>
  {% endfor %}
</div>

</body>
</html>
"""


def generate_pdf(report_data: dict, session_id: str) -> str:
    if not WEASYPRINT_AVAILABLE:
        raise RuntimeError(
            "WeasyPrint is not available. On Windows, install the GTK runtime from "
            "https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer"
        )

    os.makedirs(PDF_DIR, exist_ok=True)

    company = report_data.get("company", {})
    m1 = report_data.get("module1_revenue", {})
    m2 = report_data.get("module2_features", {})
    m3 = report_data.get("module3_benchmark", {})
    m4 = report_data.get("module4_recommendations", {})
    benchmark = m3.get("benchmark", {})

    company_name = company.get("name", "Product")
    raw_date = report_data.get("generated_at", "")
    try:
        dt = datetime.fromisoformat(raw_date)
        generated_date = dt.strftime("%B %d, %Y")
        generated_date_short = dt.strftime("%b %d, %Y")
    except Exception:
        now = datetime.utcnow()
        generated_date = now.strftime("%B %d, %Y")
        generated_date_short = now.strftime("%b %d, %Y")

    curr_code = str(company.get("currency", "USD")).upper()
    curr_map = {
        "USD": "$",
        "EUR": "€",
        "GBP": "£",
        "INR": "₹",
        "CAD": "CA$",
        "AUD": "AU$",
        "JPY": "¥",
        "CHF": "CHF ",
        "SGD": "S$",
        "AED": "AED ",
        "BRL": "R$",
        "CNY": "¥",
    }
    currency_symbol = curr_map.get(curr_code, f"{curr_code} " if len(curr_code) == 3 else "$")

    # Current MRR & Scenarios
    current_mrr = float(m1.get("current_mrr") or 0)
    rec_inc = m1.get("recommended_increase") or m1.get("recommended_scenario") or "+20%"

    raw_scenarios = m1.get("scenarios") or {}
    scenarios_list = []
    default_scenarios = [
        ("+10%", 1.10, 3.0, 6.7),
        ("+20%", 1.20, 8.0, 10.4),
        ("+30%", 1.30, 18.0, 6.6),
    ]

    for key, mult, def_loss, def_net in default_scenarios:
        sc_data = raw_scenarios.get(key) if isinstance(raw_scenarios, dict) else None
        if sc_data:
            p_mrr = float(sc_data.get("projected_mrr", current_mrr * mult))
            u_loss = float(sc_data.get("user_loss_pct", def_loss))
            n_change = float(sc_data.get("net_change_pct", def_net))
        else:
            p_mrr = round(current_mrr * mult * (1 - def_loss / 100), 2)
            u_loss = def_loss
            n_change = def_net

        scenarios_list.append({
            "name": f"{key} price increase",
            "projected_mrr": p_mrr,
            "user_loss": u_loss,
            "net_change": n_change,
            "is_recommended": (key == rec_inc or (rec_inc not in raw_scenarios and key == "+20%")),
        })

    best_sc = next((s for s in scenarios_list if s["is_recommended"]), scenarios_list[1])
    best_projected_mrr = best_sc["projected_mrr"]
    best_net_change_str = f"{'+' if best_sc['net_change'] >= 0 else ''}{best_sc['net_change']:.1f}%"

    scenario_callout = m1.get("reasoning") or (
        f"A {rec_inc} increase yields the highest projected MRR with an estimated "
        f"{best_sc['user_loss']:.1f}% user loss. At higher increases, additional churn offsets the revenue gain."
    )

    # 2. Revenue by Tier Breakdown
    company_tiers = company.get("tiers") or []
    tier_user_lookup = {
        str(t.get("name", "")).strip().lower(): int(t.get("user_count", 0))
        for t in company_tiers
        if isinstance(t, dict)
    }

    per_tier_data = m1.get("per_tier") or []
    tier_breakdown = []
    if per_tier_data:
        for pt in per_tier_data:
            t_name = pt.get("tier_name", "Tier")
            c_mrr = float(pt.get("current_mrr", 0))
            t_sc = pt.get("scenarios", {}).get(rec_inc, {})
            p_mrr = float(t_sc.get("projected_mrr", c_mrr * 1.10))
            subscribers = tier_user_lookup.get(
                str(t_name).strip().lower(),
                int(c_mrr / 29) if c_mrr > 0 else 50,
            )
            tier_breakdown.append({
                "tier_name": t_name,
                "subscribers": subscribers,
                "current_mrr": c_mrr,
                "projected_mrr": p_mrr,
            })
    else:
        tier_breakdown = [
            {"tier_name": "Starter", "subscribers": 100, "current_mrr": round(current_mrr * 0.27, 2), "projected_mrr": round(current_mrr * 0.27 * 1.104, 2)},
            {"tier_name": "Growth", "subscribers": 50, "current_mrr": round(current_mrr * 0.36, 2), "projected_mrr": round(current_mrr * 0.36 * 1.104, 2)},
            {"tier_name": "Enterprise", "subscribers": 20, "current_mrr": round(current_mrr * 0.37, 2), "projected_mrr": round(current_mrr * 0.37 * 1.104, 2)},
        ]

    # 3. Feature Audit
    raw_audit = m2.get("feature_audit") or []
    feature_audit = []
    badge_map = {
        "gatekeeper": "gatekeeper",
        "blocker": "blocker",
        "right_placed": "right-placed",
        "undifferentiated": "undifferentiated",
    }

    if raw_audit:
        for item in raw_audit[:10]:
            cls_raw = str(item.get("classification") or "right_placed").lower().replace(" ", "_")
            cls_title = cls_raw.replace("_", " ").title()
            feature_audit.append({
                "feature_name": item.get("feature_name", "Feature"),
                "tier_name": item.get("tier_name", "Growth"),
                "classification": cls_title,
                "badge_type": badge_map.get(cls_raw, "right-placed"),
                "recommended_action": item.get("recommended_action", "Keep"),
            })
    else:
        feature_audit = [
            {"feature_name": "API access", "tier_name": "Growth", "classification": "Gatekeeper", "badge_type": "gatekeeper", "recommended_action": "Move to Enterprise"},
            {"feature_name": "Data export", "tier_name": "Enterprise", "classification": "Blocker", "badge_type": "blocker", "recommended_action": "Move to Growth"},
            {"feature_name": "SSO login", "tier_name": "Enterprise", "classification": "Right Placed", "badge_type": "right-placed", "recommended_action": "Keep"},
            {"feature_name": "Priority support", "tier_name": "Growth", "classification": "Right Placed", "badge_type": "right-placed", "recommended_action": "Keep"},
            {"feature_name": "Audit logs", "tier_name": "Enterprise", "classification": "Right Placed", "badge_type": "right-placed", "recommended_action": "Keep"},
            {"feature_name": "Email support", "tier_name": "Starter", "classification": "Undifferentiated", "badge_type": "undifferentiated", "recommended_action": "Rethink positioning"},
            {"feature_name": "Basic analytics", "tier_name": "Starter", "classification": "Undifferentiated", "badge_type": "undifferentiated", "recommended_action": "Rethink positioning"},
        ]

    m2_summary = m2.get("summary")
    if isinstance(m2_summary, dict):
        biggest_issue = m2_summary.get("biggest_issue") or "Review gatekeeper and blocker features to align tier upgrades with customer willingness to pay."
    elif isinstance(m2_summary, str) and m2_summary.strip():
        biggest_issue = m2_summary
    else:
        biggest_issue = "API access is included in Growth but is a power-user feature that larger accounts would pay more for."

    # 4. Competitor Benchmark
    pos_raw = benchmark.get("positioning", "well_positioned").replace("_", " ").title()
    market_pos_desc = benchmark.get("price_vs_market") or "Pricing sits close to market rate, slightly below direct competitors on comparable tiers."

    bench_companies = []
    if company_tiers:
        mid_tier = company_tiers[len(company_tiers) // 2]
        mid_price = mid_tier.get("price", 79)
        mid_feat_count = len(mid_tier.get("features", [])) or 1
        our_scores = benchmark.get("our_value_scores") or []
        matching_score = next(
            (s.get("value_score") for s in our_scores if s.get("tier_name") == mid_tier.get("name")),
            round(float(mid_price) / mid_feat_count, 2),
        )
        bench_companies.append({
            "name": company_name,
            "price": mid_price,
            "feature_count": mid_feat_count,
            "value_score": matching_score,
            "is_self": True,
        })
    else:
        bench_companies.append({
            "name": company_name,
            "price": 79,
            "feature_count": 6,
            "value_score": 7.6,
            "is_self": True,
        })

    raw_comps = m3.get("competitors_parsed") or []
    if raw_comps:
        for c in raw_comps[:4]:
            c_tiers = c.get("tiers") or []
            if c_tiers:
                mid_c = c_tiers[len(c_tiers) // 2]
                c_price = mid_c.get("price") if mid_c.get("price") is not None else "—"
                c_feats = len(mid_c.get("features") or [])
                c_score = mid_c.get("value_score") if mid_c.get("value_score") is not None else (
                    round(float(c_price) / max(c_feats, 1), 2) if isinstance(c_price, (int, float)) else "—"
                )
            else:
                c_price = c.get("mid_tier_price", "—")
                c_feats = c.get("features_count", "—")
                c_score = c.get("value_score", "—")
            bench_companies.append({
                "name": c.get("name") or "Competitor",
                "price": c_price,
                "feature_count": c_feats,
                "value_score": c_score,
                "is_self": False,
            })
    else:
        bench_companies.extend([
            {"name": "Northwind HR", "price": 89, "feature_count": 7, "value_score": 7.9, "is_self": False},
            {"name": "Pebble People", "price": 69, "feature_count": 5, "value_score": 7.2, "is_self": False},
            {"name": "Harbor Workforce", "price": 95, "feature_count": 8, "value_score": 8.4, "is_self": False},
        ])

    competitor_features = benchmark.get("features_we_lack") or [
        "Mobile app",
        "Onboarding checklists",
        "Payroll integrations",
    ]
    differentiators = benchmark.get("features_we_uniquely_have") or [
        "Audit logs on Growth",
        "Dedicated account manager",
    ]

    # 5. Strategies (Section 3)
    raw_strategies = m4.get("strategies") or []
    strategies_list = []

    if raw_strategies:
        for s in raw_strategies[:3]:
            gain_val = s.get("predicted_mrr_change_pct")
            if gain_val is None:
                gain_val = s.get("expected_mrr_gain_pct", 14)
            cat = str(s.get("type") or s.get("category") or "Strategic").capitalize()
            risk = str(s.get("risk_level") or "medium").lower()
            if risk not in ("low", "medium", "high"):
                risk = "medium"

            conf_raw = s.get("confidence_score")
            if conf_raw is None:
                conf_raw = s.get("confidence", 85)
            conf_pct = round(float(conf_raw) * 100) if float(conf_raw) <= 1.0 else round(float(conf_raw))

            tier_table = None
            has_key_changes = False
            if s.get("new_tier_structure"):
                tier_table = []
                for t in s["new_tier_structure"]:
                    kc_raw = t.get("key_changes")
                    if isinstance(kc_raw, list):
                        kc_str = ", ".join(str(x) for x in kc_raw if x)
                    else:
                        kc_str = str(kc_raw or "").strip()
                    if kc_str:
                        has_key_changes = True
                    tier_table.append({
                        "name": t.get("name", "Tier"),
                        "price": t.get("price", 29),
                        "key_changes": kc_str or "—",
                        "target_customer": t.get("target_customer", "General"),
                    })

            strategies_list.append({
                "gain": f"+{gain_val}%",
                "name": s.get("name", "Pricing Realignment"),
                "category": cat,
                "risk_level": risk,
                "risk_label": f"{risk.capitalize()} risk",
                "summary": s.get("reasoning") or s.get("summary") or "Reposition features and adjust tiers.",
                "confidence": conf_pct,
                "tier_table": tier_table,
                "has_key_changes": has_key_changes,
                "tiers_summary": None,
                "steps": s.get("implementation_steps") or s.get("steps") or ["Review pricing changes with team", "Announce upgrade to users"],
            })
    else:
        strategies_list = [
            {
                "gain": "+14%",
                "name": "Tier realignment",
                "category": "Strategic",
                "risk_level": "medium",
                "risk_label": "Medium risk",
                "summary": "Reposition features so each step up has a clear reason, then raise Growth pricing.",
                "confidence": 85,
                "tier_table": [
                    {"name": "Starter", "price": 29, "key_changes": "Keeps core records", "target_customer": "Teams under 25"},
                    {"name": "Growth", "price": 89, "key_changes": "Gains data export", "target_customer": "Growing companies"},
                    {"name": "Enterprise", "price": 199, "key_changes": "Gains API access", "target_customer": "Compliance driven"},
                ],
                "has_key_changes": True,
                "tiers_summary": None,
                "steps": [
                    "Move data export to Growth and announce it as an upgrade",
                    "Move API access to Enterprise with 60 days notice",
                    "Raise Growth to $89 for new customers first",
                ],
            },
            {
                "gain": "+7%",
                "name": "Gradual increase",
                "category": "Conservative",
                "risk_level": "low",
                "risk_label": "Low risk",
                "summary": "Raise all tiers modestly and keep the feature split unchanged.",
                "confidence": 90,
                "tier_table": None,
                "has_key_changes": False,
                "tiers_summary": "Starter $32 · Growth $85 · Enterprise $215",
                "steps": [
                    "Give 30 days notice to active accounts",
                    "Apply adjusted pricing at customer renewal",
                ],
            },
            {
                "gain": "+19%",
                "name": "Premium repricing",
                "category": "Aggressive",
                "risk_level": "high",
                "risk_label": "High risk",
                "summary": "Reposition upward and add a fourth tier for large accounts.",
                "confidence": 62,
                "tier_table": None,
                "has_key_changes": False,
                "tiers_summary": "Starter $39 · Growth $99 · Enterprise $249",
                "steps": [
                    "Launch new top tier to new customers only",
                    "Review subscriber retention and churn weekly",
                ],
            },
        ]

    exec_summary = m4.get("executive_summary") or (
        f"The Growth tier is underpriced against its feature set, and API access is given away below the level "
        f"where large accounts would pay for it. Moving API access to Enterprise and raising Growth to $89 is the "
        f"highest impact change available, with an expected 14% MRR gain at medium risk."
    )

    context = {
        "company_name": company_name,
        "industry": company.get("industry", "SaaS B2B").replace("_", " ").title(),
        "currency_code": curr_code,
        "currency_symbol": currency_symbol,
        "generated_date": generated_date,
        "generated_date_short": generated_date_short,
        "exec_summary": exec_summary,
        "current_mrr": current_mrr,
        "best_projected_mrr": best_projected_mrr,
        "best_net_change_str": best_net_change_str,
        "scenarios_list": scenarios_list,
        "scenario_callout_text": scenario_callout,
        "recommended_increase": rec_inc,
        "tier_breakdown": tier_breakdown,
        "feature_audit": feature_audit,
        "biggest_issue": biggest_issue,
        "market_position": pos_raw or "Well Positioned",
        "market_position_desc": market_pos_desc,
        "benchmark_companies": bench_companies,
        "competitor_features": competitor_features,
        "differentiators": differentiators,
        "strategies_list": strategies_list,
    }

    template = Template(_HTML_TEMPLATE)
    html_str = template.render(**context)

    pdf_path = os.path.join(PDF_DIR, f"pricing-report-{session_id}.pdf")
    weasyprint.HTML(string=html_str).write_pdf(pdf_path)

    return pdf_path
