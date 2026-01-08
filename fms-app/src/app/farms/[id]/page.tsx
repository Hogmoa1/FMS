import prisma from "@/lib/prisma";
import MapWrapper from "@/components/gis/MapWrapper";
import Link from "next/link";
import { redirect } from "next/navigation";
import { deleteField } from "@/app/actions/farms";
import TerraSidebar, { SidebarItem } from "@/components/layout/TerraSidebar";

export default async function FarmDetailsPage({ params }: { params: Promise<{ id: string }> }) {
    const { id } = await params;
    const farm = await prisma.farm.findUnique({
        where: { id },
        include: { fields: { orderBy: { createdAt: 'desc' } } }
    });

    if (!farm) {
        redirect("/farms");
    }

    const featureCollection = {
        type: "FeatureCollection",
        features: farm.fields
            .filter(f => f.geometry)
            .map(f => {
                try {
                    const geom = JSON.parse(f.geometry!);
                    return {
                        type: "Feature",
                        id: f.id,
                        geometry: geom,
                        properties: { name: f.name, size: f.size, id: f.id }
                    };
                } catch (e) {
                    return null;
                }
            })
            .filter(Boolean)
    };

    return (
        <div className="flex h-screen w-full bg-terra-sidebar overflow-hidden">
            {/* Left Sidebar */}
            <TerraSidebar
                title="Ihre Felder"
                footer={
                    <Link
                        href={`/farms/${farm.id}/add-field`}
                        className="flex items-center justify-center gap-2 w-full py-4 bg-brand-emerald/10 hover:bg-brand-emerald/20 text-brand-emerald rounded-2xl transition-all group border border-brand-emerald/20"
                    >
                        <div className="w-6 h-6 rounded-full bg-brand-emerald text-white flex items-center justify-center group-hover:scale-110 transition-transform">
                            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M12 4v16m8-8H4" /></svg>
                        </div>
                        <span className="font-bold">Feld hinzufügen</span>
                    </Link>
                }
            >
                {farm.fields.length === 0 ? (
                    <div className="py-20 text-center px-4">
                        <div className="w-16 h-16 bg-white/5 rounded-3xl flex items-center justify-center mx-auto mb-4 border border-white/5">
                            <svg className="w-8 h-8 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
                        </div>
                        <p className="text-gray-500 font-medium italic">Keine Felder angelegt</p>
                    </div>
                ) : (
                    farm.fields.map(field => (
                        <SidebarItem
                            key={field.id}
                            name={field.name || "Unbenannt"}
                            subtitle={`${field.size.toFixed(2)} ha`}
                            shape={
                                <div className="w-10 h-10 border-2 border-white/20 rounded-lg flex items-center justify-center">
                                    <svg className="w-6 h-6 text-white/40" viewBox="0 0 24 24" fill="currentColor">
                                        <path d="M4 4h16v16H4V4z" opacity="0.3" />
                                    </svg>
                                </div>
                            }
                        />
                    ))
                )}
            </TerraSidebar>

            {/* Main Map Content */}
            <main className="flex-1 relative h-full">
                <MapWrapper featureCollection={featureCollection} />
            </main>
        </div>
    );
}
