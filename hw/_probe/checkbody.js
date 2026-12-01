const fs = require('fs');
const s = fs.readFileSync(process.argv[2], 'utf8');
new Function('eda', '__CLI__', 'return (async () => {' + s + '\n})();');
console.log('syntax ok', s.length);
