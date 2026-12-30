const filter = document.querySelector('#group');
const query = document.querySelector('#query');
const entries = Array.from(document.querySelectorAll('.entry'));
const count = document.querySelector('#count');

function showMatches() {
  const words = query.value.toLowerCase().trim().split(/\s+/);
  let shown = 0;
  for (const entry of entries) {
    const matched = (!filter.value || entry.dataset.group === filter.value)
      && words.every(word => entry.textContent.toLowerCase().includes(word));
    entry.hidden = !matched;
    if (matched) shown++;
  }
  count.textContent = shown + ' of ' + entries.length + ' skills';
  document.querySelector('#empty').hidden = shown !== 0;
  document.querySelector('#rows').scrollTop = 0;
}
filter.addEventListener('change', showMatches);
query.addEventListener('input', showMatches);
document.querySelector('#filters').hidden = false;
showMatches();

const user = location.hostname.match(/^([a-z0-9-]+)\.github\.io$/i);
const repo = location.pathname.split('/')[1];
if (user && /^[a-z0-9_-][a-z0-9_.-]*$/i.test(repo) && repo !== 'index.html') {
  const project = user[1] + '/' + repo;
  const link = document.querySelector('#github');
  link.href = 'https://github.com/' + project;
  link.hidden = false;
  document.querySelector('#commands').textContent =
    'git clone https://github.com/' + project + '.git\ncd ' + repo + '\npython pourframe.py demo';
}
