const fs = require('node:fs/promises');
const path = require('node:path');
const sharp = require('sharp');

async function main() {
    const dir = process.argv[2];
    for (const name of await fs.readdir(dir)) {
        if (!name.endsWith('.svg')) continue;
        const svg = path.join(dir, name);
        await sharp(svg).resize(256).png().toFile(svg.replace(/\.svg$/, '.png'));
    }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
