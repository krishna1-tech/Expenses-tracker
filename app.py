<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Expense Ledger — Personal Finance Tracker</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.4/chart.umd.min.js"></script>
  <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
<div class="wrap">

  <!-- HEADER -->
  <header>
    <div class="brand">
      <div class="logo">💰</div>
      <div class="brand-text">
        <p class="eyebrow">Personal Finance Tracker</p>
        <h1>Expense Ledger</h1>
      </div>
    </div>
    <div class="header-stat">
      <div class="lbl">Spent this month</div>
      <div class="big">₹ {{ "%.2f"|format(month_total) }}</div>
    </div>
  </header>

  <!-- STATS BAR -->
  <div class="stats-bar">
    <div class="stat-card good">
      <div class="s-lbl">Total Logged</div>
      <div class="s-val">₹{{ "{:,.0f}".format(total.total) }}</div>
    </div>
    <div class="stat-card">
      <div class="s-lbl">Transactions</div>
      <div class="s-val">{{ total.count }}</div>
    </div>
    <div class="stat-card">
      <div class="s-lbl">Avg per Entry</div>
      <div class="s-val">₹{{ "{:,.0f}".format(total.total / total.count if total.count else 0) }}</div>
    </div>
    <div class="stat-card danger">
      <div class="s-lbl">⚠ Flagged</div>
      <div class="s-val">{{ flagged }}</div>
    </div>
  </div>

  <div class="grid">

    <!-- LEFT COLUMN -->
    <div>
      <!-- ADD FORM -->
      <div class="panel">
        <div class="panel-head"><h2>New Expense</h2></div>
        <form method="POST" action="{{ url_for('add') }}">
          <div class="form-grid">
            <div class="field span2">
              <label for="description">Description</label>
              <input id="description" name="description" type="text"
                     placeholder="e.g. Swiggy dinner, Uber to college, Netflix" required>
            </div>
            <div class="field">
              <label for="amount">Amount (₹)</label>
              <input id="amount" name="amount" type="number"
                     min="0" step="0.01" placeholder="0.00" required>
            </div>
            <div class="field">
              <label for="date">Date</label>
              <input id="date" name="date" type="date" value="{{ today }}" required>
            </div>
            <div class="field span2">
              <label for="category">Category</label>
              <select id="category" name="category">
                <option value="">🤖 Auto-detect from description</option>
                {% for c in categories %}
                <option value="{{ c }}">{{ c }}</option>
                {% endfor %}
              </select>
            </div>
            <button type="submit" class="btn-add span2">+ Add to Ledger</button>
          </div>
        </form>
        <p class="hint">
          Leave category on <b>Auto-detect</b> — the Python backend reads your description
          using rule-based logic and assigns a category automatically (e.g. "zomato" → Food,
          "uber" → Transport). Entries significantly above your usual spend in a category
          get flagged ⚠ automatically.
        </p>
      </div>

      <!-- TRANSACTION LOG -->
      <div class="panel">
        <div class="panel-head">
          <h2>Transaction Log</h2>
          <span class="badge">{{ expenses|length }} {{ "entry" if expenses|length == 1 else "entries" }}</span>
        </div>
        <ul class="log">
          {% if expenses|length == 0 %}
            <li class="empty">No entries yet.<br>Add your first expense above.</li>
          {% else %}
            {% for e in expenses %}
            <li class="entry">
              <div class="entry-l">
                <div class="date-chip">{{ e.date[5:] }}</div>
                <div>
                  <div class="desc">{{ e.description }}</div>
                  <span class="cat-pill {{ 'unusual' if e.is_unusual else '' }}">
                    {{ e.category }}{% if e.auto_categorized %} · auto{% endif %}
                  </span>
                </div>
              </div>
              <div class="entry-r">
                <div class="amt">₹ {{ "%.2f"|format(e.amount) }}</div>
                {% if e.is_unusual %}
                  <span class="flag-lbl">⚠ unusual spend</span>
                {% endif %}
                <form method="POST" action="{{ url_for('delete', eid=e.id) }}" style="display:inline">
                  <button class="btn-del" title="Delete">×</button>
                </form>
              </div>
            </li>
            {% endfor %}
          {% endif %}
        </ul>
      </div>
    </div>

    <!-- RIGHT COLUMN -->
    <div>
      <!-- DONUT CHART -->
      <div class="panel">
        <div class="panel-head"><h2>Spending by Category</h2></div>
        {% if cat_summary|length == 0 %}
          <p class="empty" style="padding:20px 0">No data yet.</p>
        {% else %}
          <canvas id="catChart"></canvas>
          <div class="legend" id="legend"></div>
        {% endif %}
      </div>

      <!-- CAT BREAKDOWN TABLE -->
      {% if cat_summary|length > 0 %}
      <div class="panel">
        <div class="panel-head"><h2>Category Breakdown</h2></div>
        {% set max_total = cat_summary[0].total %}
        {% for row in cat_summary %}
        <div style="padding:8px 0; border-bottom:1px solid var(--paper2);">
          <div style="display:flex;justify-content:space-between;margin-bottom:5px;">
            <span style="font-size:13.5px;">{{ row.category }}</span>
            <span style="font-family:'IBM Plex Mono',monospace;font-weight:600;font-size:13px;">₹{{ "{:,.0f}".format(row.total) }}</span>
          </div>
          <div style="background:var(--paper2);height:5px;border-radius:3px;overflow:hidden;">
            <div style="height:100%;background:var(--green-mid);border-radius:3px;width:{{ (row.total / max_total * 100)|int }}%;"></div>
          </div>
        </div>
        {% endfor %}
      </div>
      {% endif %}

      <!-- MONTHLY VIEW -->
      {% if month_summary|length > 0 %}
      <div class="panel">
        <div class="panel-head"><h2>By Month</h2></div>
        {% set max_m = month_summary | map(attribute='total') | max %}
        {% for row in month_summary %}
        <div class="month-row">
          <span class="m-lbl">{{ row.month }}</span>
          <div class="m-bar-wrap">
            <div class="m-bar" style="width:{{ (row.total / max_m * 100)|int }}%"></div>
          </div>
          <span class="m-val">₹{{ "{:,.0f}".format(row.total) }}</span>
        </div>
        {% endfor %}
      </div>
      {% endif %}
    </div>
  </div>

  <footer>EXPENSE LEDGER · Python (Flask) + SQLite · Rule-based Categorization · Anomaly Flagging</footer>
</div>

<script>
const cats = {{ cat_summary | tojson }};
const COLORS = {
  Food:"#2B5233", Transport:"#4A7C59", Shopping:"#9B3826",
  Bills:"#8A6D3B", Entertainment:"#3B5E8A", Health:"#6B3B7A", Other:"#7A7570"
};
if (cats.length) {
  const labels = cats.map(c => c.category);
  const data   = cats.map(c => c.total);
  const bg     = labels.map(l => COLORS[l] || "#8A8478");
  new Chart(document.getElementById('catChart'), {
    type:'doughnut',
    data:{ labels, datasets:[{ data, backgroundColor:bg, borderColor:'#fff', borderWidth:3 }] },
    options:{ plugins:{ legend:{ display:false } }, cutout:'65%' }
  });
  document.getElementById('legend').innerHTML = labels.map((l,i) =>
    `<span class="leg-item"><span class="dot" style="background:${bg[i]}"></span>${l}</span>`
  ).join('');
}
</script>
</body>
</html>
