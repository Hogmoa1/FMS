import prisma from './src/lib/prisma';

async function debugFieldGeometry() {
    const field = await prisma.field.findFirst({
        select: {
            id: true,
            name: true,
            size: true,
            geometry: true
        }
    });

    if (!field) {
        console.log('No fields found');
        return;
    }

    console.log('Field:', field.name);
    console.log('Size in DB:', field.size);
    console.log('Geometry type:', typeof field.geometry);
    console.log('Geometry length:', field.geometry?.length);
    console.log('First 200 chars:', field.geometry?.substring(0, 200));

    if (field.geometry) {
        try {
            const parsed = JSON.parse(field.geometry);
            console.log('\nParsed geometry:');
            console.log('Type:', parsed.type);
            console.log('Has coordinates:', !!parsed.coordinates);
            if (parsed.coordinates) {
                console.log('Coordinates structure:', Array.isArray(parsed.coordinates) ? 'Array' : typeof parsed.coordinates);
                console.log('Coordinates length:', parsed.coordinates?.length);
            }
        } catch (e) {
            console.log('Failed to parse geometry:', e);
        }
    }
}

debugFieldGeometry()
    .catch(console.error)
    .finally(() => prisma.$disconnect());
