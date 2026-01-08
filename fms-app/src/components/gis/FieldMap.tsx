'use client';

import { useState, useEffect, useCallback, useRef } from 'react';
import { MapContainer, TileLayer, GeoJSON, useMap, useMapEvents, Pane } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import { fetchWfsFeatures } from '@/app/actions/gis';
import { detectArea } from '@/lib/gis';

// Fix for default icons in Leaflet
import 'leaflet-defaulticon-compatibility';
import 'leaflet-defaulticon-compatibility/dist/leaflet-defaulticon-compatibility.css';

interface FieldMapProps {
  onSelectField?: (field: { id: string, geometry: string, size: number, name?: string }) => void;
  featureCollection?: any;
  initialCenter?: { lat: number; lng: number } | null;
  drawing?: boolean;
  selectedFieldId?: string | null;
}

export default function FieldMap({ onSelectField, featureCollection, initialCenter, drawing, selectedFieldId }: FieldMapProps) {
  const [position] = useState<[number, number]>([48.3069, 14.2858]);
  const [features, setFeatures] = useState<any>(featureCollection || null);
  const [status, setStatus] = useState<{ loading: boolean, error?: string }>({ loading: false });
  const [selectedFeature, setSelectedFeature] = useState<any>(null);
  const [zoomLevel, setZoomLevel] = useState(13);

  const debounceTimerRef = useRef<NodeJS.Timeout | null>(null);

  const loadFields = useCallback(async (map: L.Map) => {
    const currentZoom = map.getZoom();
    setZoomLevel(currentZoom);

    if (currentZoom < 14) {
      setStatus({ loading: false });
      return;
    }

    setStatus({ loading: true });
    const bounds = map.getBounds();
    const bbox = `${bounds.getWest()},${bounds.getSouth()},${bounds.getEast()},${bounds.getNorth()}`;

    try {
      const data = await fetchWfsFeatures(bbox);
      if (data && data.features) {
        setFeatures(data);
        setStatus({ loading: false });
      }
    } catch (err: any) {
      setStatus({ loading: false, error: "GIS-Fehler" });
    }
  }, []);

  useEffect(() => {
    if (featureCollection) {
      setFeatures(featureCollection);
    }
  }, [featureCollection]);

  const debouncedLoadFields = useCallback((map: L.Map) => {
    if (featureCollection) return;
    if (debounceTimerRef.current) clearTimeout(debounceTimerRef.current);
    debounceTimerRef.current = setTimeout(() => loadFields(map), 800);
  }, [loadFields, featureCollection]);

  const handleFeatureClick = (feature: any, layer: L.Layer) => {
    if (selectedFeature?.layer && selectedFeature.layer instanceof L.Path) {
      selectedFeature.layer.setStyle({ color: '#fff', fillOpacity: 0.1, weight: 3 });
    }

    if (layer instanceof L.Path) {
      layer.setStyle({
        color: '#f59e0b', // TerraZo Orange
        weight: 5,
        fillOpacity: 0.3,
        fillColor: '#f59e0b'
      });
    }

    const size = detectArea(feature.properties, feature.geometry);
    const name = feature.properties?.SCHLAG_NAME || feature.properties?.name || "";

    setSelectedFeature({ feature, layer, size, name });
    if (onSelectField) {
      onSelectField({
        id: feature.id || feature.properties?.id,
        geometry: JSON.stringify(feature.geometry),
        size,
        name
      });
    }
  };

  return (
    <div className="relative w-full h-full bg-[#1a1a1a] overflow-hidden">
      {/* Search Bar - Top Center */}
      <div className="terra-map-overlay top-6 left-1/2 -translate-x-1/2 w-[450px]">
        <div className="glass-dark rounded-2xl flex items-center p-1 shadow-2xl">
          <div className="pl-4 pr-3 text-white/40">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" /></svg>
          </div>
          <input
            type="text"
            placeholder="Suche nach Ort, Postleitzahl oder Adresse"
            className="bg-transparent border-none outline-none text-white text-sm w-full py-2.5 placeholder:text-white/30 font-medium"
          />
        </div>
      </div>

      {/* Profile / Menu - Top Right */}
      <div className="terra-map-overlay top-6 right-6 flex items-center gap-3">
        <button className="w-12 h-12 glass-dark rounded-full flex items-center justify-center text-[#10b981]">
          <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 24 24"><path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z" /></svg>
        </button>
        <button className="w-12 h-12 glass-dark rounded-full flex items-center justify-center text-white">
          <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M4 6h16M4 12h16m-7 6h7" /></svg>
        </button>
      </div>

      {/* Map Actions - Bottom Right */}
      <div className="terra-map-overlay bottom-8 right-6 flex flex-col gap-3">
        <div className="flex flex-col glass-dark rounded-3xl overflow-hidden">
          <button className="p-3.5 text-white hover:bg-white/10 border-b border-white/5 transition-colors">
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M12 6v6m0 0v6m0-6h6m-6 0H6" /></svg>
          </button>
          <button className="p-3.5 text-white hover:bg-white/10 transition-colors">
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M20 12H4" /></svg>
          </button>
        </div>
        <button className="w-12 h-12 glass-dark rounded-full flex items-center justify-center text-white">
          <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M9 20l-5.447-2.724A2 2 0 013 15.382V6.618a2 2 0 011.553-1.944L9 4m0 16l6-3m-6 3V4m6 13l5.447 2.724A2 2 0 0021 17.118V8.382a2 2 0 00-1.553-1.944L15 4m0 13V4" /></svg>
        </button>
        <button className="w-12 h-12 bg-[#10b981] rounded-full flex items-center justify-center text-white shadow-lg shadow-emerald-500/20">
          <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" /></svg>
        </button>
      </div>

      <MapContainer
        center={position}
        zoom={zoomLevel}
        scrollWheelZoom={true}
        style={{ height: '100%', width: '100%', background: '#1a1a1a' }}
        zoomControl={false}
      >
        <TileLayer
          url="https://maps.wien.gv.at/basemap/bmaporthofoto30cm/normal/google3857/{z}/{y}/{x}.jpg"
          attribution='&copy; <a href="https://www.basemap.at">basemap.at</a>'
        />

        <Pane name="labels" style={{ zIndex: 600, pointerEvents: 'none' }}>
          <TileLayer
            url="https://maps.wien.gv.at/basemap/bmapoverlay/normal/google3857/{z}/{y}/{x}.png"
            opacity={0.4}
          />
        </Pane>

        <Pane name="interactive-fields" style={{ zIndex: 650, pointerEvents: 'auto' }}>
          {features && features.features && (
            <GeoJSON
              key={`geojson-terra-${features.features.length}-${zoomLevel}-${drawing}`}
              data={features}
              style={() => ({
                color: '#fff',
                weight: 3,
                opacity: 0.7,
                fillColor: '#fff',
                fillOpacity: 0.15,
                interactive: true
              })}
              onEachFeature={(feature, layer) => {
                const size = detectArea(feature.properties, feature.geometry);

                if (size > 0) {
                  layer.bindTooltip(`${size.toFixed(2)} ha`, {
                    permanent: true,
                    direction: 'center',
                    className: 'field-area-tooltip'
                  });
                }

                layer.on({
                  mousedown: (e) => {
                    L.DomEvent.stopPropagation(e);
                  },
                  click: (e) => {
                    console.log("[Map] Feature clicked:", feature.properties?.SCHLAG_NAME || feature.id);
                    L.DomEvent.stopPropagation(e);
                    handleFeatureClick(feature, layer);
                  },
                  mouseover: (e) => {
                    if (layer instanceof L.Path) {
                      layer.setStyle({ fillOpacity: 0.3, weight: 5 });
                      (layer as any).bringToFront();
                    }
                  },
                  mouseout: (e) => {
                    if (layer instanceof L.Path && selectedFeature?.feature?.id !== feature.id) {
                      layer.setStyle({ fillOpacity: 0.15, weight: 3 });
                    }
                  }
                });
              }}
            />
          )}
        </Pane>

        <MapInitializer onReady={loadFields} />
        <MapEventsHandler onMoveEnd={debouncedLoadFields} />
        <MapCenterHandler initialCenter={initialCenter} />
        <MapSelectionHandler selectedFieldId={selectedFieldId} features={features} />
      </MapContainer>

      {/* Mini loading indicator */}
      {status.loading && (
        <div className="terra-map-overlay bottom-8 left-8 p-3 rounded-2xl glass-dark flex items-center gap-3">
          <div className="w-2.5 h-2.5 bg-[#10b981] rounded-full animate-pulse"></div>
          <span className="text-[10px] font-black uppercase tracking-widest text-[#10b981]">Synchronisiere</span>
        </div>
      )}
    </div>
  );
}

function MapInitializer({ onReady }: { onReady: (map: L.Map) => void }) {
  const map = useMap();
  useEffect(() => {
    if (!map) return;
    setTimeout(() => { map.invalidateSize(); onReady(map); }, 500);
  }, [map, onReady]);
  return null;
}

function MapEventsHandler({ onMoveEnd }: { onMoveEnd: (map: L.Map) => void }) {
  const map = useMapEvents({ moveend: () => onMoveEnd(map), zoomend: () => onMoveEnd(map) });
  return null;
}

function MapCenterHandler({ initialCenter }: { initialCenter?: { lat: number; lng: number } | null }) {
  const map = useMap();
  useEffect(() => {
    if (initialCenter) {
      map.setView([initialCenter.lat, initialCenter.lng], 16, { animate: true });
    }
  }, [map, initialCenter]);
  return null;
}

function MapSelectionHandler({ selectedFieldId, features }: { selectedFieldId?: string | null, features: any }) {
  const map = useMap();

  useEffect(() => {
    if (!selectedFieldId || !features || !features.features) return;

    const feature = features.features.find((f: any) => (f.id || f.properties?.id) === selectedFieldId);
    if (feature && feature.geometry) {
      const geoJsonLayer = L.geoJSON(feature);
      const bounds = geoJsonLayer.getBounds();
      if (bounds.isValid()) {
        map.flyToBounds(bounds, { padding: [50, 50], duration: 1.5 });
      }
    }
  }, [selectedFieldId, features, map]);

  return null;
}
