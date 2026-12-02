from flask import render_template_string

BASE_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>EcoGrab V2 — Office Recycling Classifier & Logger</title>
    <style>
        * { box-sizing: border-box; font-family: 'Segoe UI', system-ui, sans-serif; }
        body { background: #f1f5f9; color: #0f172a; margin: 0; padding: 24px; }
        .container { max-width: 820px; margin: 0 auto; }
        .header {
            background: #0f172a; color: #ffffff; padding: 24px 28px;
            border-radius: 14px; margin-bottom: 20px;
            display: flex; justify-content: space-between; align-items: center;
        }
        .header h1 { margin: 0; font-size: 1.6rem; color: #38bdf8; }
        .header p { margin: 4px 0 0; font-size: 0.9rem; color: #cbd5e1; }
        .card {
            background: #ffffff; padding: 24px 28px; border-radius: 14px;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.06); margin-bottom: 20px;
        }
        h2 { margin-top: 0; font-size: 1.2rem; border-bottom: 2px solid #e2e8f0; padding-bottom: 8px; }
        .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
        label { display: block; font-weight: 600; margin-bottom: 6px; font-size: 0.92rem; }
        input, select {
            width: 100%; padding: 10px 12px; border: 1.5px solid #cbd5e1;
            border-radius: 8px; font-size: 0.95rem;
        }
        input:focus, select:focus { outline: none; border-color: #0284c7; }
        .btn {
            background: #16a34a; color: white; border: none; padding: 12px 20px;
            font-size: 1rem; font-weight: 600; border-radius: 8px; cursor: pointer;
            width: 100%; margin-top: 16px;
        }
        .btn:hover { background: #15803d; }
        .alert-error {
            background: #fee2e2; border-left: 5px solid #dc2626; color: #991b1b;
            padding: 12px 16px; border-radius: 8px; margin-bottom: 16px; font-weight: 600;
        }
        .result-box { padding: 18px; border-radius: 10px; margin-bottom: 20px; }
        .result-green { background: #dcfce7; border-left: 6px solid #16a34a; color: #14532d; }
        .result-amber { background: #fef3c7; border-left: 6px solid #d97706; color: #78350f; }
        .result-red   { background: #fee2e2; border-left: 6px solid #dc2626; color: #7f1d1d; }
        .result-blue  { background: #e0f2fe; border-left: 6px solid #0284c7; color: #0c4a6e; }
        .stats-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; text-align: center; }
        .stat-tile { background: #f8fafc; border: 1px solid #e2e8f0; padding: 16px; border-radius: 10px; }
        .stat-num { font-size: 1.6rem; font-weight: 700; color: #0f172a; }
        .stat-label { font-size: 0.85rem; color: #475569; margin-top: 4px; }
        table { width: 100%; border-collapse: collapse; margin-top: 12px; font-size: 0.88rem; }
        th, td { text-align: left; padding: 10px; border-bottom: 1px solid #e2e8f0; }
        th { background: #f8fafc; color: #334155; }
    </style>
</head>
<body>
<div class="container">
    <div class="header">
        <div>
            <h1>EcoGrab V2</h1>
            <p>Smart Office Waste Classifier &amp; Recycling Logger</p>
        </div>
    </div>

    {% if result %}
    <div class="result-box result-{{ result.color }}">
        <h3 style="margin:0 0 6px;">Result: {{ result.status }}</h3>
        <p style="margin:0 0 8px; font-size:1rem;"><strong>Disposal Instruction:</strong> {{ result.instruction }}</p>
        <p style="margin:0; font-size:0.85rem;">
            Logged by <strong>{{ result.name }}</strong> ({{ result.dept }}) &bull;
            Weight: <strong>{{ result.weight }} kg</strong> &bull;
            CO<sub>2</sub> Saved: <strong>{{ result.co2_saved }} kg</strong> &bull;
            Timestamp: {{ result.timestamp }}
        </p>
    </div>
    {% endif %}

    <div class="card">
        <h2>Log Office Waste Item</h2>
        {% if error %}
        <div class="alert-error">{{ error }}</div>
        {% endif %}
        <form method="POST" action="/">
            <div class="grid-2">
                <div>
                    <label for="employee_name">Employee Name *</label>
                    <input type="text" id="employee_name" name="employee_name"
                           placeholder="e.g. Azfar" value="{{ form_data.get('employee_name', '') }}">
                </div>
                <div>
                    <label for="department_code">Department / Team Code</label>
                    <select id="department_code" name="department_code">
                        <option value="">-- Select Department --</option>
                        {% for code, label in departments.items() %}
                        <option value="{{ code }}" {% if form_data.get('department_code') == code %}selected{% endif %}>
                            {{ code }} ({{ label }})
                        </option>
                        {% endfor %}
                    </select>
                </div>
            </div>

            <div class="grid-2" style="margin-top: 14px;">
                <div>
                    <label for="category_code">Category Code *</label>
                    <select id="category_code" name="category_code">
                        <option value="">-- Select Category --</option>
                        {% for code, label in categories.items() %}
                        <option value="{{ code }}" {% if form_data.get('category_code') == code %}selected{% endif %}>
                            {{ code }} — {{ label }}
                        </option>
                        {% endfor %}
                    </select>
                </div>
                <div>
                    <label for="weight_kg">Weight (in kg) *</label>
                    <input type="number" step="0.01" id="weight_kg" name="weight_kg"
                           placeholder="e.g. 0.25" value="{{ form_data.get('weight_kg', '') }}">
                </div>
            </div>

            <div style="margin-top: 14px;">
                <label for="waste_condition">Waste Condition *</label>
                <select id="waste_condition" name="waste_condition">
                    <option value="">-- Select Current Condition --</option>
                    {% for cond in conditions %}
                    <option value="{{ cond }}" {% if form_data.get('waste_condition') == cond %}selected{% endif %}>
                        {{ cond }}
                    </option>
                    {% endfor %}
                </select>
            </div>

            <button type="submit" class="btn">Classify &amp; Save Waste Log</button>
        </form>
    </div>

    <div class="card">
        <h2>Company Recycling Statistics</h2>
        <div class="stats-grid">
            <div class="stat-tile">
                <div class="stat-num">{{ stats.total_logs }}</div>
                <div class="stat-label">Total Items Logged</div>
            </div>
            <div class="stat-tile">
                <div class="stat-num">{{ stats.recycled_kg }} kg</div>
                <div class="stat-label">Waste Diverted</div>
            </div>
            <div class="stat-tile">
                <div class="stat-num">{{ stats.total_co2_saved }} kg</div>
                <div class="stat-label">Est. CO<sub>2</sub> Saved</div>
            </div>
        </div>

        {% if stats.recent_logs %}
        <h3 style="margin-top:20px; font-size:1rem;">Recent Office Logs</h3>
        <table>
            <thead>
                <tr>
                    <th>Name</th>
                    <th>Dept</th>
                    <th>Category</th>
                    <th>Weight</th>
                    <th>Classification</th>
                    <th>Timestamp</th>
                </tr>
            </thead>
            <tbody>
                {% for row in stats.recent_logs %}
                <tr>
                    <td>{{ row['employee_name'] }}</td>
                    <td>{{ row['department_code'] }}</td>
                    <td>{{ row['category_code'] }}</td>
                    <td>{{ row['weight_kg'] }} kg</td>
                    <td>{{ row['classification_status'] }}</td>
                    <td>{{ row['logged_at'] }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        {% endif %}
    </div>
</div>
</body>
</html>
"""

def render_ecograb_page(departments, categories, conditions, stats, error=None, result=None, form_data=None):
    return render_template_string(
        BASE_HTML,
        departments=departments,
        categories=categories,
        conditions=conditions,
        stats=stats,
        error=error,
        result=result,
        form_data=form_data or {}
    )