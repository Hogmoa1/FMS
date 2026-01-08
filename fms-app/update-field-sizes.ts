import prisma from './src/lib/prisma';
import { calculateArea } from './src/lib/gis';

async function updateFieldSizes() {
    const fields = await prisma.field.findMany({
        select: {
            id: true,
            name: true,
            size: true,
            geometry: true
        }
    });

    console.log(`Found ${fields.length} fields to update`);

    for (const field of fields) {
        if (field.geometry) {
            const calculatedSize = calculateArea(field.geometry);

            if (calculatedSize > 0) {
                await prisma.field.update({
                    where: { id: field.id },
                    data: { size: calculatedSize }
                });
                console.log(`✓ Updated ${field.name}: ${calculatedSize.toFixed(2)} ha`);
            } else {
                console.log(`✗ Could not calculate size for ${field.name}`);
            }
        }
    }

    console.log('Done!');
}

updateFieldSizes()
    .catch(console.error)
    .finally(() => prisma.$disconnect());
