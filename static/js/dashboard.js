
let topChart, hourChart, sentChart;

async function loadData(){
  const r = await fetch('/api/metrics');
  return r.json();
}

function updateSub(name, data, global){
  document.getElementById('subTitle').textContent = name ? name : 'Global';
  const img = document.getElementById('wordcloudImg');
  const metrics = document.getElementById('subMetrics');
  const posts = document.getElementById('subTopPosts');

  if(!name){
    img.src = '/static/' + global.global_wordcloud;
    metrics.innerHTML = `Total posts: ${global.basic.total_posts}`;
    posts.innerHTML = '';
    drawSentiment(global.sentiment);
    updateHourlyChart(global.hourly);
    return;
  }

  const m = data.metrics;
  img.src = '/static/' + data.wordcloud_image;
  metrics.innerHTML = `Posts: ${m.posts}<br>Avg score: ${m.avg_score}<br>Avg comments: ${m.avg_comments}`;
  posts.innerHTML = m.top_posts.map(p=>`
    <a href="${p.url}" target="_blank" style="text-decoration: none; color: inherit;">
      <div class="card mb-1 p-2" style="cursor: pointer;">
        <b>${p.title}</b><br>
        <small>Score ${p.score} • Comments ${p.num_comments}</small>
      </div>
    </a>
  `).join('');
  drawSentiment(m.sentiment);
  updateHourlyChart(m.hourly);
}

function drawSentiment(sent){
  const ctx = document.getElementById('sentimentChart').getContext('2d');
  if(sentChart) sentChart.destroy();
  sentChart = new Chart(ctx, {
    type:'pie',
    data:{ labels:Object.keys(sent), datasets:[{ data:Object.values(sent) }]}
  });
}

function updateHourlyChart(hourlyData){
  hourChart.data.datasets[0].data = hourlyData.map(h=>h.posts);
  hourChart.update();
}

(async ()=>{
  const d = await loadData();

  // dropdown
  const sel = document.getElementById('subSelect');
  sel.innerHTML = `<option value="">Global</option>` + d.all_subreddits.map(s=>`<option>${s}</option>`).join('');
  sel.onchange = ()=> updateSub(sel.value, d.per_subreddit[sel.value], d);

  // top subs chart
  topChart = new Chart(document.getElementById('topSubsChart'), {
    type:'bar',
    data:{ labels:d.top_subreddits.map(s=>s.subreddit), datasets:[{ label:'Posts', data:d.top_subreddits.map(s=>s.posts) }]},
    options:{ scales:{ y:{ beginAtZero:true }}}
  });

  document.getElementById('topSubsChart').onclick = e=>{
    const p = topChart.getElementsAtEventForMode(e,'nearest',{intersect:true},true);
    if(p.length){
      const sub = topChart.data.labels[p[0].index];
      sel.value = sub;
      updateSub(sub, d.per_subreddit[sub], d);
    }
  };

  // hourly
  hourChart = new Chart(document.getElementById('hourChart'), {
    type:'line',
    data:{ labels:[...Array(24).keys()], datasets:[{ label:'Posts', data:d.hourly.map(h=>h.posts) }]}
  });

  updateSub('', null, d);
})();
