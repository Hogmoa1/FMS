'use server';

import axios from 'axios';

export async function fetchWfsFeatures(bbox: string) {
    console.log(`[WFS] Starting fetch for BBOX: ${bbox}`);

    const services = [
        { url: 'https://ags.doris.at/arcgis/services/HVD/MapServer/WFSServer', layers: ['HVD:INVEKOS_FELDSTUECKE_2024', 'HVD:INVEKOS_SCHLAEGE_2024'] },
        { url: 'https://vws.ama.at/invekos-inspire/wfs', layers: ['ama:INVEKOS_SCHLAEGE_2024_2', 'ama:INVEKOS_SCHLAEGE_2024_1'] },
        { url: 'https://inspire.gv.at/wfs/inspire_schlaege_2024-1', layers: ['inspire_schlaege_2024_1'] }
    ];

    for (const service of services) {
        for (const typeName of service.layers) {
            try {
                console.log(`[WFS] Trying ${service.url} -> ${typeName}`);
                const response = await axios.get(service.url, {
                    params: {
                        service: 'WFS',
                        version: '2.0.0',
                        request: 'GetFeature',
                        typeNames: typeName,
                        outputFormat: 'GEOJSON',
                        bbox: bbox,
                        srsName: 'EPSG:4326',
                        count: 100
                    },
                    timeout: 4000
                });

                if (response.data?.features?.length > 0) {
                    console.log(`[WFS] SUCCESS: Found ${response.data.features.length} features!`);
                    return response.data;
                }
            } catch (err: any) {
                console.log(`[WFS] FAILED ${typeName}: ${err.message}`);
            }
        }
    }

    try {
        // Final fallback with swapped BBOX for Doris
        const [minx, miny, maxx, maxy] = bbox.split(',');
        const swappedBbox = `${miny},${minx},${maxy},${maxx}`;

        const lastTry = await axios.get('https://ags.doris.at/arcgis/services/HVD/MapServer/WFSServer', {
            params: {
                service: 'WFS',
                version: '2.0.0',
                request: 'GetFeature',
                typeNames: 'HVD:INVEKOS_FELDSTUECKE_2024',
                outputFormat: 'GEOJSON',
                bbox: swappedBbox,
                srsName: 'EPSG:4326'
            },
            timeout: 5000
        });

        if (lastTry.data?.features?.length > 0) return lastTry.data;

    } catch (error: any) {
        console.error('[WFS] CRITICAL ERROR:', error.message);
    }

    return { type: 'FeatureCollection', features: [] };
}

export async function geocodeAddress(address: string) {
    if (!address) return null;
    console.log(`[Geocode] Searching for: ${address}`);

    try {
        const response = await axios.get('https://nominatim.openstreetmap.org/search', {
            params: {
                q: address + ', Austria',
                format: 'json',
                limit: 1
            },
            headers: { 'User-Agent': 'FMS-App-v1' },
            timeout: 5000
        });

        if (response.data?.[0]) {
            const result = {
                lat: parseFloat(response.data[0].lat),
                lng: parseFloat(response.data[0].lon)
            };
            console.log(`[Geocode] Found: ${result.lat}, ${result.lng}`);
            return result;
        }
    } catch (error) {
        console.error('[Geocode] Error:', (error as any).message);
    }
    return null;
}
