const { PrismaClient } = require('@prisma/client');
const prisma = new PrismaClient();

async function checkData() {
    try {
        const fields = await prisma.field.findMany({
            take: 20,
            select: {
                id: true,
                name: true,
                size: true,
                geometry: true
            }
        });

        console.log('\n--- DATABASE INSPECTION (Fields) ---');
        console.log('Total Fields found:', fields.length);

        fields.forEach((f, i) => {
            let geoInfo = 'Empty';
            if (f.geometry) {
                try {
                    // Check for nested/stringified data
                    let g = f.geometry;
                    let iterations = 0;
                    while (typeof g === 'string' && iterations < 5) {
                        try {
                            const parsed = JSON.parse(g);
                            if (parsed === g) break;
                            g = parsed;
                            iterations++;
                        } catch (e) { break; }
                    }

                    geoInfo = `Type: ${g.type || 'None'}`;
                    if (g.coordinates) {
                        const depth = (arr) => Array.isArray(arr) ? 1 + depth(arr[0]) : 0;
                        geoInfo += `, Coords Depth: ${depth(g.coordinates)}`;
                        geoInfo += `, Stringified Iterations: ${iterations}`;
                    }
                } catch (e) {
                    geoInfo = 'Invalid JSON';
                }
            }
            console.log(`[${i + 1}] ID: ${f.id} | Name: ${f.name} | Size: ${f.size} | Geo: ${geoInfo}`);
        });
        console.log('-------------------------------------\n');
    } catch (err) {
        console.error('Error during inspection:', err);
    } finally {
        await prisma.$disconnect();
    }
}

checkData();
