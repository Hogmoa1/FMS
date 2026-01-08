import prisma from './src/lib/prisma';

// Simple polygon area calculation using Shoelace formula
function calculatePolygonArea(coordinates: number[][]): number {
    if (!coordinates || coordinates.length < 3) return 0;

    let area = 0;
    const n = coordinates.length;

    for (let i = 0; i < n; i++) {
        const j = (i + 1) % n;
        area += coordinates[i][0] * coordinates[j][1];
        area -= coordinates[j][0] * coordinates[i][1];
    }

    area = Math.abs(area) / 2;

    // Convert from degrees² to hectares (approximate for small areas)
    // 1 degree ≈ 111km at equator, so 1 degree² ≈ 12321 km² ≈ 1232100 ha
    // For Austria (lat ~48°), correction factor is cos(48°) ≈ 0.67
    const areaHa = area * 1232100 * 0.67;

    return areaHa;
}

async function convertLineStringsToPolygons() {
    const fields = await prisma.field.findMany({
        select: {
            id: true,
            name: true,
            geometry: true
        }
    });

    console.log(`Found ${fields.length} fields to process\n`);

    for (const field of fields) {
        if (!field.geometry) {
            console.log(`✗ ${field.name}: No geometry`);
            continue;
        }

        try {
            const geom = JSON.parse(field.geometry);

            if (geom.type === 'LineString') {
                // Convert LineString to Polygon by closing the ring
                const coords = geom.coordinates;

                // Close the ring if not already closed
                const firstPoint = coords[0];
                const lastPoint = coords[coords.length - 1];
                const isClosed = firstPoint[0] === lastPoint[0] && firstPoint[1] === lastPoint[1];

                const ringCoords = isClosed ? coords : [...coords, firstPoint];

                // Create polygon
                const polygon = {
                    type: 'Polygon',
                    coordinates: [ringCoords],
                    bbox: geom.bbox
                };

                // Calculate area
                const areaHa = calculatePolygonArea(ringCoords);

                // Update database
                await prisma.field.update({
                    where: { id: field.id },
                    data: {
                        geometry: JSON.stringify(polygon),
                        size: areaHa
                    }
                });

                console.log(`✓ ${field.name}: LineString → Polygon (${areaHa.toFixed(2)} ha)`);
            } else if (geom.type === 'Polygon') {
                // Already a polygon, just calculate area
                const ringCoords = geom.coordinates[0];
                const areaHa = calculatePolygonArea(ringCoords);

                await prisma.field.update({
                    where: { id: field.id },
                    data: { size: areaHa }
                });

                console.log(`✓ ${field.name}: Already Polygon (${areaHa.toFixed(2)} ha)`);
            } else {
                console.log(`✗ ${field.name}: Unknown geometry type: ${geom.type}`);
            }
        } catch (e: any) {
            console.log(`✗ ${field.name}: Error - ${e.message}`);
        }
    }

    console.log('\n✅ Done! Please refresh your browser to see the updated field sizes.');
}

convertLineStringsToPolygons()
    .catch(console.error)
    .finally(() => prisma.$disconnect());
