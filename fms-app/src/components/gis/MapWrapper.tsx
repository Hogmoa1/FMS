'use client';

import dynamic from 'next/dynamic';
import { ComponentProps } from 'react';

// Define the props type to match FieldMap
interface FieldMapProps {
    onSelectField?: (field: { id: string, geometry: string, size: number, name?: string }) => void;
    featureCollection?: any;
    initialCenter?: { lat: number; lng: number } | null;
    drawing?: boolean;
    selectedFieldId?: string | null;
}


const DynamicFieldMap = dynamic<FieldMapProps>(() => import('./FieldMap'), {
    ssr: false,
    loading: () => <div className="h-[600px] w-full bg-gray-100 animate-pulse flex items-center justify-center">Lade Karte...</div>
});

export default DynamicFieldMap;
