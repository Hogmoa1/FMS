/**
 * Legendary Robust Area Calculation for Agricultural Fields
 * Supports: WGS84, MGI/GK, UTM, Web Mercator, and diverse GeoJSON formats
 */

export const calculateArea = (geometry: any): number => {
    if (!geometry) return 0;

    // 1. Unpack JSON/Strings recursively
    let geom = geometry;
    while (typeof geom === 'string' && (geom.trim().startsWith('{') || geom.trim().startsWith('['))) {
        try {
            const parsed = JSON.parse(geom);
            if (parsed === geom) break;
            geom = parsed;
        } catch (e) {
            break;
        }
    }

    // 2. Recursive Geometry Traversal
    const extractPolygons = (obj: any): any[][][] => {
        if (!obj || typeof obj !== 'object') return [];

        // Handle Feature/FeatureCollection
        if (obj.type === 'Feature') return extractPolygons(obj.geometry);
        if (obj.type === 'FeatureCollection') return (obj.features || []).flatMap((f: any) => extractPolygons(f));
        if (obj.type === 'GeometryCollection') return (obj.geometries || []).flatMap((g: any) => extractPolygons(g));

        const type = (obj.type || '').toLowerCase();
        if (type === 'polygon') return [obj.coordinates || []];
        if (type === 'multipolygon') return obj.coordinates || [];

        // Fallback: Check if it's already an array of rings or coordinates
        if (Array.isArray(obj)) {
            if (obj.length === 0) return [];
            // Is it [ [ [p1], [p2] ] ]? (Polygon coordinates)
            const first = obj[0];
            const second = Array.isArray(first) ? first[0] : null;
            if (Array.isArray(second) && typeof second[0] === 'number') {
                return [obj];
            }
            // Is it [ [ [ [p1] ] ] ]? (MultiPolygon coordinates)
            const third = Array.isArray(second) ? second[0] : null;
            if (Array.isArray(third)) {
                return obj;
            }
        }

        return [];
    };

    const polygons = extractPolygons(geom);
    if (polygons.length === 0) return 0;

    // 3. Coordinate Normalization (Point extraction)
    const getXY = (p: any): [number, number] => {
        if (Array.isArray(p)) {
            // Check for [ [lng, lat] ] double nesting anomalies
            const x = Array.isArray(p[0]) ? p[0][0] : p[0];
            const y = Array.isArray(p[0]) ? p[0][1] : p[1];
            return [parseFloat(x), parseFloat(y)];
        }
        if (p && typeof p === 'object') {
            const x = p.lng ?? p.x ?? p.longitude ?? p.lon ?? p.east;
            const y = p.lat ?? p.y ?? p.latitude ?? p.north;
            return [parseFloat(x), parseFloat(y)];
        }
        return [NaN, NaN];
    };

    // 4. Shoelace Formula with Offset Precision Shifting
    const getRingArea = (ring: any[]): number => {
        if (!Array.isArray(ring) || ring.length < 3) return 0;

        const [x0, y0] = getXY(ring[0]);
        if (isNaN(x0) || isNaN(y0)) return 0;

        let area = 0;
        for (let i = 0; i < ring.length - 1; i++) {
            const [x1, y1] = getXY(ring[i]);
            const [x2, y2] = getXY(ring[i + 1]);

            if (isNaN(x1) || isNaN(y1) || isNaN(x2) || isNaN(y2)) continue;

            // Shift to origin x0, y0 to avoid precision loss on large coordinates
            area += (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0);
        }

        // Final segment back to start is 0 in shifted coords
        return area / 2;
    };

    let totalRawArea = 0;
    polygons.forEach(poly => {
        if (!Array.isArray(poly)) return;
        poly.forEach((ring, idx) => {
            const a = getRingArea(ring);
            if (idx === 0) totalRawArea += Math.abs(a);
            else totalRawArea -= Math.abs(a); // Holes
        });
    });

    if (totalRawArea <= 0.0000000000001) return 0;

    // 5. Advanced Projection Detection
    const firstPoint = getXY(polygons[0][0][0]);
    const x = firstPoint[0];
    const y = firstPoint[1];

    // Austria Region Check (Lat 46-49, Lon 9-18)
    // Degrees check:
    if (Math.abs(x) < 200 && Math.abs(y) < 200) {
        let lat = y;
        let lon = x;
        // Swap if looks like [lat, lon]
        if (Math.abs(x) > 40 && Math.abs(x) < 50 && Math.abs(y) > 9 && Math.abs(y) < 18) {
            lat = x;
            lon = y;
        }

        const latRef = lat || 48.2;
        const latMeters = 111132;
        const lonMeters = 111320 * Math.cos(latRef * (Math.PI / 180));
        return (totalRawArea * latMeters * lonMeters) / 10000; // Result in Hectares
    }

    // Metric check (UTM, GK, Web Mercator)
    if (Math.abs(x) > 1000000 || Math.abs(y) > 1000000) {
        // Web Mercator (EPSG:3857) - Correction needed
        const lat = Math.abs(y) > 1000000
            ? Math.atan(Math.exp(y / 6378137)) * 2 - Math.PI / 2
            : (y * Math.PI / 180);
        const factor = Math.pow(Math.cos(lat), 2);
        return (totalRawArea * factor) / 10000;
    }

    // Direct m2 to ha
    return totalRawArea / 10000;
};

export const detectArea = (properties: any, geometry?: any): number => {
    if (!properties && !geometry) return 0;

    if (properties && typeof properties === 'object') {
        const p: Record<string, any> = {};
        Object.keys(properties).forEach(k => p[k.toLowerCase().replace(/[^a-z0-9]/g, '')] = properties[k]);

        const keys = ['size', 'area', 'flaeche', 'hektar', 'hectare', 'ha', 'flaecheha', 'shapearea', 'starea', 'parcelarea'];
        for (const k of keys) {
            if (p[k] !== undefined && p[k] !== null) {
                const val = parseFloat(String(p[k]));
                if (!isNaN(val) && val > 0) {
                    if (val > 2000 || ['sqm', 'm2', 'shape', 'starea'].some(s => k.includes(s))) return val / 10000;
                    return val;
                }
            }
        }
    }

    return calculateArea(geometry);
};
