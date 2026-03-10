const fs = require('fs');
const path = require('path');

function walk(dir) {
    let results = [];
    const list = fs.readdirSync(dir);
    list.forEach(file => {
        file = path.join(dir, file);
        const stat = fs.statSync(file);
        if (stat && stat.isDirectory()) {
            results = results.concat(walk(file));
        } else if (file.endsWith('.jsx')) {
            results.push(file);
        }
    });
    return results;
}

const files = walk('c:/Users/ASUS/OneDrive/Desktop/Projects/Phishing-ML/phishguard-frontend/src');

files.forEach(f => {
    let content = fs.readFileSync(f, 'utf8');
    let original = content;

    // Protect buttons & brand colors from text-white replacement
    // Replace text-white everywhere with a temporary marker, except some specific places

    content = content.replace(/\bbg-zinc-950\b/g, 'bg-slate-50 dark:bg-zinc-950');
    content = content.replace(/\bbg-zinc-900\b/g, 'bg-white dark:bg-zinc-900');
    content = content.replace(/\bbg-zinc-800\b/g, 'bg-slate-100 dark:bg-zinc-800');

    content = content.replace(/bg-zinc-950\/(\d+)/g, 'bg-slate-50/$1 dark:bg-zinc-950/$1');
    content = content.replace(/bg-zinc-900\/(\d+)/g, 'bg-white/$1 dark:bg-zinc-900/$1');
    content = content.replace(/bg-zinc-800\/(\d+)/g, 'bg-slate-100/$1 dark:bg-zinc-800/$1');

    content = content.replace(/\bborder-zinc-800\b/g, 'border-slate-200 dark:border-zinc-800');
    content = content.replace(/\bborder-zinc-700\b/g, 'border-slate-300 dark:border-zinc-700');
    content = content.replace(/border-zinc-800\/(\d+)/g, 'border-slate-200/$1 dark:border-zinc-800/$1');

    content = content.replace(/\btext-zinc-600\b/g, 'text-slate-400 dark:text-zinc-600');
    content = content.replace(/\btext-zinc-500\b/g, 'text-slate-500 dark:text-zinc-500');
    content = content.replace(/\btext-zinc-400\b/g, 'text-slate-600 dark:text-zinc-400');
    content = content.replace(/\btext-zinc-300\b/g, 'text-slate-700 dark:text-zinc-300');

    // Replace standard white text
    content = content.replace(/\btext-white\b/g, 'text-slate-900 dark:text-white');

    // Some fixes specifically for hard-coded dark classes in App.jsx
    content = content.replace('bg-zinc-950 dark:bg-zinc-950', 'bg-slate-50 dark:bg-zinc-950');

    if (content !== original) {
        fs.writeFileSync(f, content, 'utf8');
        console.log('Fixed:', f);
    }
});

console.log('Done.');
