// Use current origin for API if on same domain, otherwise localhost (dev mode)
const API_URL = window.location.port === "8080" 
    ? "http://localhost:8000/api/v1"  // Python http.server (UI) -> Uvicorn (API)
    : "/api/v1";                      // Production / Integrated Uvicorn

function updateRangeVal(input) {
    input.nextElementSibling.innerText = input.value;
}

function switchTab(tab) {
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
    
    event.target.classList.add('active');
    document.getElementById(`tab-${tab}`).classList.add('active');
}

// File handling
const fileInput = document.getElementById('cvFile');
const dropZone = document.getElementById('dropZone');
const fileNameDisplay = document.getElementById('fileName');
let currentFileBase64 = null;

fileInput.addEventListener('change', handleFileSelect);

function handleFileSelect(e) {
    const file = e.target.files[0];
    if (!file) return;
    
    fileNameDisplay.innerText = file.name;
    
    const reader = new FileReader();
    reader.onload = function(evt) {
        currentFileBase64 = evt.target.result; // Data URL
    };
    reader.readAsDataURL(file);
}

async function evaluateCandidate() {
    const btn = document.querySelector('.action-btn');
    const originalText = btn.innerHTML;
    btn.innerHTML = `<div class="loader"></div> Processing...`;
    btn.disabled = true;

    try {
        // Collect Data
        const req = {
            job_id: "test_job_" + Date.now(),
            config: {
                skills_weight: parseFloat(document.getElementById('w_skills').value),
                experience_weight: parseFloat(document.getElementById('w_exp').value),
                quiz_weight: parseFloat(document.getElementById('w_quiz').value),
                education_weight: parseFloat(document.getElementById('w_edu').value)
            },
            requirements: {
                must_have_skills: document.getElementById('mustHaves').value.split(',').map(s => s.trim()).filter(s => s),
                nice_to_have_skills: document.getElementById('niceHaves').value.split(',').map(s => s.trim()).filter(s => s),
                min_experience_years: parseFloat(document.getElementById('minExp').value),
                required_degree: document.getElementById('degree').value
            },
            candidate: {
                candidate_id: document.getElementById('candId').value,
                quiz_score: parseFloat(document.getElementById('candQuiz').value),
                years_of_experience: parseFloat(document.getElementById('candExp').value),
                education_level: document.getElementById('candDegree').value,
                cv_text: document.getElementById('tab-text').classList.contains('active') ? document.getElementById('cvText').value : null,
                cv_base64: document.getElementById('tab-upload').classList.contains('active') ? currentFileBase64 : null
            }
        };

        console.log("Sending:", req);

        const res = await fetch(`${API_URL}/evaluate`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(req)
        });

        if (!res.ok) throw new Error("API Error: " + res.statusText);
        
        const data = await res.json();
        renderResults(data);

    } catch (err) {
        alert("Error: " + err.message);
        console.error(err);
    } finally {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
}

function renderResults(data) {
    const panel = document.getElementById('resultsPanel');
    panel.classList.remove('hidden');

    // Score Circle
    const circle = document.getElementById('scoreCircle');
    const scoreVal = document.getElementById('scoreValue');
    const badge = document.getElementById('rankBadge');
    
    scoreVal.innerText = Math.round(data.final_score);
    const dashArray = `${data.final_score}, 100`;
    circle.setAttribute('stroke-dasharray', dashArray);
    
    // Color based on score
    let color = '#ff7675'; // red
    if(data.final_score >= 85) color = '#00b894'; // green
    else if(data.final_score >= 60) color = '#fdcb6e'; // orange
    
    circle.style.stroke = color;
    badge.innerText = data.rank_tier;
    badge.style.color = color;

    // Breakdown
    document.getElementById('barSkills').style.width = data.breakdown.skills_score + '%';
    document.getElementById('valSkills').innerText = data.breakdown.skills_score + '%';
    
    document.getElementById('barExp').style.width = data.breakdown.experience_score + '%';
    document.getElementById('valExp').innerText = data.breakdown.experience_score + '%';
    
    document.getElementById('barEdu').style.width = data.breakdown.education_score + '%';
    document.getElementById('valEdu').innerText = data.breakdown.education_score + '%';
    
    document.getElementById('barQuiz').style.width = data.breakdown.quiz_score + '%';
    document.getElementById('valQuiz').innerText = data.breakdown.quiz_score + '%';

    // Explanations
    const list = document.getElementById('explanationList');
    list.innerHTML = '';
    data.explanation.forEach(text => {
        const li = document.createElement('li');
        li.innerText = text;
        list.appendChild(li);
    });
}

/* Quiz Logic */
const questions = [
    {
        q: "Which data structure is LIFO?",
        opt: ["Queue", "Stack", "Array", "Tree"],
        a: 1
    },
    {
        q: "What is the time complexity of binary search?",
        opt: ["O(n)", "O(n^2)", "O(log n)", "O(1)"],
        a: 2
    },
    {
        q: "In REST API, which method is idempotent?",
        opt: ["POST", "PUT", "PATCH", "Interactive"],
        a: 1
    },
    {
        q: "Python: What is mutable?",
        opt: ["Tuple", "String", "List", "Integer"],
        a: 2
    },
    {
        q: "SQL: Which keyword removes duplicates?",
        opt: ["UNIQUE", "DISTINCT", "DIFFERENT", "SINGLE"],
        a: 1
    }
];

function openQuiz() {
    const container = document.getElementById('quizQuestionContainer');
    container.innerHTML = '';
    
    questions.forEach((item, idx) => {
        const html = `
            <div class="quiz-question">
                <p>${idx + 1}. ${item.q}</p>
                <div class="quiz-options">
                    ${item.opt.map((opt, oIdx) => `
                        <label>
                            <input type="radio" name="q${idx}" value="${oIdx}"> ${opt}
                        </label>
                    `).join('')}
                </div>
            </div>
        `;
        container.innerHTML += html;
    });
    
    document.getElementById('quizModal').classList.remove('hidden');
}

function closeQuiz() {
    document.getElementById('quizModal').classList.add('hidden');
}

function submitQuiz() {
    let score = 0;
    questions.forEach((item, idx) => {
        const selected = document.querySelector(`input[name="q${idx}"]:checked`);
        if(selected && parseInt(selected.value) === item.a) {
            score++;
        }
    });
    
    // Calculate 0-100
    const finalScore = (score / questions.length) * 100;
    document.getElementById('candQuiz').value = finalScore;
    
    closeQuiz();
    alert(`Quiz Completed! Score: ${finalScore}`);
}
