// Dashboard/chat interface logic
function sendChat() {
    var input = document.getElementById("chat-input");
    var msg = (input.value || '').trim();
    if (!msg) { return false; }
    var eli5 = document.getElementById("eli5").checked;
    var chatWindow = document.getElementById("chat-window");
    chatWindow.innerHTML += "<div><b>You:</b> " + msg + "</div>";
    input.value = "";
    input.disabled = true;
    input.blur();
    fetch("/api/chat", {
        method: "POST",
        headers: {"Content-Type":"application/json"},
        body: JSON.stringify({message: msg, eli5: eli5})
    }).then(resp => resp.json())
      .then(data => {
         chatWindow.innerHTML += "<div><b>Bot:</b> " + (data.response || data.error) + "</div>";
         chatWindow.scrollTop = chatWindow.scrollHeight;
      }).catch(err => {
          chatWindow.innerHTML += "<div><b>Error:</b> " + (err && err.message ? err.message : 'Request failed') + "</div>";
      }).finally(() => {
          input.disabled = false;
          input.focus();
      });
    return false;
}

// removed compareModels UI and handler

function convertCurrency() {
    var amt = document.getElementById("amount").value;
    var fromC = document.getElementById("from-currency").value.toUpperCase();
    var toC = document.getElementById("to-currency").value.toUpperCase();
    var resDiv = document.getElementById("conversion-result");
    fetch("/api/convert", {
        method: "POST",
        headers: {"Content-Type":"application/json"},
        body: JSON.stringify({from_currency: fromC, to_currency: toC, amount: amt})
    }).then(resp=>resp.json()).then(data=>{
        if(data.converted) {
          resDiv.innerHTML = `<b>${amt} ${fromC} = ${data.converted} ${toC}</b> <br>(Rate: ${data.rate})`;
          setTimeout(()=>location.reload(),600); // reload for recent conversions
        } else {
          resDiv.innerText = data.error;
        }
    });
    return false;
}

// Transactions Demo
function makeTxn() {
    var amt = parseFloat(document.getElementById('txn-amount').value || '0');
    var desc = document.getElementById('txn-desc').value || '';
    var statusDiv = document.getElementById('txn-status');
    var body = document.getElementById('txn-body');
    statusDiv.innerText = 'Processing Transaction…';
    fetch('/make_transaction', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({amount: amt, description: desc})
    }).then(r=>r.json()).then(d=>{
        if (d.error) { statusDiv.innerText = d.error; return; }
        statusDiv.innerText = `Success! Transaction ID: ${d.id}`;
        // Refresh history
        fetch('/api/transactions').then(r=>r.json()).then(list=>{
            body.innerHTML = '';
            (list || []).forEach(t=>{
                body.innerHTML += `<tr><td>${t.id}</td><td>${t.amount}</td><td>${t.description}</td><td>${t.status}</td><td>${t.timestamp}</td></tr>`;
            });
        });
    });
    return false;
}

// Tax Calculator
function calcTax() {
    var income = parseFloat(document.getElementById('tax-income').value || '0');
    var deductions = parseFloat(document.getElementById('tax-deductions').value || '0');
    var expenses = parseFloat(document.getElementById('tax-expenses').value || '0');
    var res = document.getElementById('tax-result');
    var ex = document.getElementById('tax-explanation');
    fetch('/api/tax/calc', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({annual_income: income, deductions: deductions, expenses: expenses})
    }).then(r=>r.json()).then(d=>{
        if (d.error) { res.innerText = d.error; return; }
        var r = d.result || {};
        var slabs = (r.slabs || []).map(s=>`₹${s.amount} @ ${(s.rate*100)}% = ₹${s.tax}`).join('\n');
        res.innerText = `Taxable: ₹${r.taxable_income}\nTax: ₹${r.tax}\nEffective Rate: ${r.effective_rate}%\nSlabs:\n${slabs}`;
        if (d.explanation) ex.innerHTML = `<i>${d.explanation}</i>`;
    });
    return false;
}

function calcTaxIndividual() {
    var payload = {
        id: crypto.randomUUID ? crypto.randomUUID() : String(Date.now()),
        name: document.getElementById('ind-name').value || '',
        age: +(document.getElementById('ind-age').value || 0),
        residential_status: document.getElementById('ind-res').value,
        income: {
            salary: +(document.getElementById('ind-salary').value || 0),
            business_income: +(document.getElementById('ind-biz').value || 0),
            capital_gains: +(document.getElementById('ind-cg').value || 0),
            rental_income: +(document.getElementById('ind-rent').value || 0),
            interest_income: +(document.getElementById('ind-interest').value || 0),
            other_income: +(document.getElementById('ind-other').value || 0)
        },
        deductions: {
            investments: +(document.getElementById('ind-invest').value || 0),
            loan_interest: +(document.getElementById('ind-loanint').value || 0),
            medical_insurance: +(document.getElementById('ind-med').value || 0),
            donations: +(document.getElementById('ind-donate').value || 0),
            standard_deduction: +(document.getElementById('ind-std').value || 0)
        },
        taxes_paid: {
            tds: +(document.getElementById('ind-tds').value || 0),
            advance_tax: +(document.getElementById('ind-adv').value || 0)
        }
    };
    var res = document.getElementById('ind-result');
    res.innerText = 'Calculating Tax…';
    fetch('/calculate_tax/individual', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify(payload)
    }).then(r=>r.json()).then(d=>{
        if (d.error) { res.innerText = d.error; return; }
        res.innerText = JSON.stringify(d, null, 2);
        var s = document.getElementById('ind-suggest');
        if (s && d.ai_suggestions) s.innerHTML = `<i>${d.ai_suggestions}</i>`;
        loadTaxHistory();
    });
    return false;
}

function calcTaxOrganization() {
    var payload = {
        id: crypto.randomUUID ? crypto.randomUUID() : String(Date.now()),
        name: document.getElementById('org-name').value || '',
        type: document.getElementById('org-type').value || '',
        country: document.getElementById('org-country').value || '',
        income: {
            revenue: +(document.getElementById('org-rev').value || 0),
            other_income: +(document.getElementById('org-oinc').value || 0)
        },
        expenses: {
            operating_expenses: +(document.getElementById('org-opex').value || 0),
            cogs: +(document.getElementById('org-cogs').value || 0),
            depreciation: +(document.getElementById('org-depr').value || 0),
            interest: +(document.getElementById('org-int').value || 0),
            r_and_d: +(document.getElementById('org-rnd').value || 0)
        },
        exemptions: {
            industry_incentives: +(document.getElementById('org-incent').value || 0),
            tax_holidays: +(document.getElementById('org-holiday').value || 0)
        },
        taxes_paid: {
            tds: +(document.getElementById('org-tds').value || 0),
            advance_tax: +(document.getElementById('org-adv').value || 0),
            foreign_tax_credit: +(document.getElementById('org-ftc').value || 0)
        }
    };
    var res = document.getElementById('org-result');
    res.innerText = 'Calculating Tax…';
    fetch('/calculate_tax/organization', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify(payload)
    }).then(r=>r.json()).then(d=>{
        if (d.error) { res.innerText = d.error; return; }
        res.innerText = JSON.stringify(d, null, 2);
        var s = document.getElementById('org-suggest');
        if (s && d.ai_suggestions) s.innerHTML = `<i>${d.ai_suggestions}</i>`;
        loadTaxHistory();
    });
    return false;
}

function loadTaxHistory() {
    fetch('/api/tax/history').then(r=>r.json()).then(d=>{
        var pre = document.getElementById('tax-history');
        if (pre) pre.innerText = JSON.stringify(d || [], null, 2);
    });
}

// Banking - Transfer
function doTransfer() {
    var to = document.getElementById('tf-to').value;
    var amt = parseFloat(document.getElementById('tf-amount').value || '0');
    var res = document.getElementById('tf-result');
    fetch('/api/banking/transfer', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({to: to, amount: amt})
    }).then(r=>r.json()).then(d=>{
        if (d.error) { res.innerText = d.error; }
        else {
            res.innerText = `Transfer successful. Your new balance: ₹${d.from_balance}. Recipient balance: ₹${d.to_balance}`;
            setTimeout(()=>location.reload(), 600);
        }
    });
    return false;
}

// EMI Calculator
function calcEmi() {
    var p = document.getElementById('emi-principal').value;
    var r = document.getElementById('emi-rate').value;
    var t = document.getElementById('emi-tenure').value;
    fetch('/api/calc/emi', {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({principal: p, rate: r, tenure: t})
    }).then(r=>r.json()).then(data=>{
        var res = data.result;
        document.getElementById('emi-result').innerHTML =
          `EMI: ₹${res.emi} <br>Total Payable: ₹${res.total_payment} <br>Interest: ₹${res.interest}`;
        var img = document.getElementById('emi-chart');
        img.src = '/' + data.chart_path;
        img.style.display = 'block';
        if (data.explanation) {
          var ex = document.getElementById('emi-explanation');
          if (ex) { ex.innerHTML = `<i>${data.explanation}</i>`; }
        }
    });
    return false;
}

function calcSip() {
    var m = document.getElementById('sip-monthly').value;
    var r = document.getElementById('sip-rate').value;
    var y = document.getElementById('sip-years').value;
    fetch('/api/calc/sip', {
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({monthly: m, rate: r, years: y})
    }).then(r=>r.json()).then(data=>{
        var res = data.result;
        document.getElementById('sip-result').innerHTML =
          `Future Value: ₹${res.future_value} <br>Invested: ₹${res.invested} <br>Gain: ₹${res.gain}`;
        var img = document.getElementById('sip-chart');
        img.src = '/' + data.chart_path;
        img.style.display = 'block';
        if (data.explanation) {
          var ex = document.getElementById('sip-explanation');
          if (ex) { ex.innerHTML = `<i>${data.explanation}</i>`; }
        }
    });
    return false;
}

function calcRetire() {
    var m = document.getElementById('retire-monthly').value;
    var r = document.getElementById('retire-rate').value;
    var y = document.getElementById('retire-years').value;
    fetch('/api/calc/retirement', {
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({monthly: m, rate: r, years: y})
    }).then(r=>r.json()).then(data=>{
        var res = data.result;
        document.getElementById('retire-result').innerHTML =
          `Projected Value: ₹${res.future_value} <br>Saved: ₹${res.invested} <br>Gain: ₹${res.gain}`;
        var img = document.getElementById('retire-chart');
        img.src = '/' + data.chart_path;
        img.style.display = 'block';
        if (data.explanation) {
          var ex = document.getElementById('retire-explanation');
          if (ex) { ex.innerHTML = `<i>${data.explanation}</i>`; }
        }
    });
    return false;
}

// News Page Loader
function loadNews() {
    var eli5 = document.getElementById('news-eli5').checked;
    var url = "/api/news?eli5=" + eli5;
    fetch(url)
      .then(r=>r.json())
      .then(news=>{
          var artDiv = document.getElementById("news-articles");
          artDiv.innerHTML = "";
          news.forEach(item=>{
            artDiv.innerHTML += `<div class="news-item">
              <a href="${item.url}" target="_blank"><b>${item.title}</b></a>
              <p>${item.summary}</p>
            </div>`;
          });
      });
}

// AI Tools (Gemini 2.5)
function aiGuidance() {
    var q = document.getElementById('guidance-query').value || '';
    var res = document.getElementById('guidance-result');
    var eli5 = document.getElementById('eli5') ? document.getElementById('eli5').checked : false;
    var profile = {
        age: +(document.getElementById('g-age').value || 0) || null,
        income: +(document.getElementById('g-income').value || 0) || null,
        current_savings: +(document.getElementById('g-savings').value || 0) || null,
        debts: +(document.getElementById('g-debts').value || 0) || null,
        financial_goals: (document.getElementById('g-goals').value || '').split(',').map(s=>s.trim()).filter(Boolean),
        risk_tolerance: document.getElementById('g-risk').value,
        employment_status: document.getElementById('g-employment').value
    };
    fetch('/api/ai/guidance', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({profile: profile, query: q, eli5: eli5})
    }).then(r=>r.json()).then(d=>{ res.innerText = d.advice || d.error; });
    return false;
}

function aiBudgetSummary() {
    var res = document.getElementById('budget-result');
    var eli5 = document.getElementById('eli5') ? document.getElementById('eli5').checked : false;
    var target = +(document.getElementById('budget-target').value || 0) || null;
    var focus = (document.getElementById('budget-focus').value || '').split(',').map(s=>s.trim()).filter(Boolean);
    var period = parseInt(document.getElementById('budget-period').value || '1', 10) || 1;
    fetch('/api/ai/budget-summary', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({eli5: eli5, preferences: {target_savings: target, focus_categories: focus, period_months: period}})
    }).then(r=>r.json()).then(d=>{ res.innerText = d.summary || d.error; });
    return false;
}

function aiSpendingInsights() {
    var res = document.getElementById('insights-result');
    var eli5 = document.getElementById('eli5') ? document.getElementById('eli5').checked : false;
    var profile = {
        age: +(document.getElementById('si-age').value || 0) || null,
        income: +(document.getElementById('si-income').value || 0) || null,
        target_budget: +(document.getElementById('si-budget').value || 0) || null,
        priorities: (document.getElementById('si-priorities').value || '').split(',').map(s=>s.trim()).filter(Boolean)
    };
    fetch('/api/ai/spending-insights', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({profile: profile, eli5: eli5})
    }).then(r=>r.json()).then(d=>{ res.innerText = d.insights || d.error; });
    return false;
}

function aiDemographicRespond() {
    var m = document.getElementById('demo-message').value || '';
    var ageRange = document.getElementById('demo-age-range').value || '';
    var region = document.getElementById('demo-region').value || '';
    var literacy = document.getElementById('demo-literacy').value || 'intermediate';
    var res = document.getElementById('demo-result');
    var eli5 = document.getElementById('eli5') ? document.getElementById('eli5').checked : false;
    fetch('/api/ai/demographic-respond', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({demographic: {age_range: ageRange, region: region, literacy: literacy}, message: m, eli5: eli5})
    }).then(r=>r.json()).then(d=>{ res.innerText = d.response || d.error; });
    return false;
}
