import prisma from "@/lib/prisma";
import { redirect } from "next/navigation";
import FarmDetailsClient from "./FarmDetailsClient";
import { calculateArea } from "@/lib/gis";

export default async function FarmDetailsPage({ params }: { params: Promise<{ id: string }> }) {
    const { id } = await params;
    const farm = await prisma.farm.findUnique({
        where: { id },
        include: {
            fields: {
                orderBy: { createdAt: 'desc' },
                include: {
                    cropYears: {
                        orderBy: { year: 'desc' },
                        include: { ops: { orderBy: { date: 'desc' } } }
                    }
                }
            }
        }
    });

    if (!farm) {
        redirect("/farms");
    }

    // Process fields on the server for maximum reliability
    const processedFields = farm.fields.map(field => {
        // Calculate area if it's 0 or missing
        const calcSize = calculateArea(field.geometry);
        const finalSize = (field.size && field.size > 0.001) ? field.size : calcSize;

        console.log(`[SERVER] Field ${field.name}: DB=${field.size}, Calc=${calcSize}, Final=${finalSize}`);

        return {
            id: field.id,
            name: field.name,
            size: finalSize,
            geometry: field.geometry,
            cropYears: field.cropYears as any
        };
    });

    const featureCollection = {
        type: "FeatureCollection",
        features: processedFields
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
        <FarmDetailsClient
            farm={{ id: farm.id, name: farm.name }}
            fields={processedFields}
            featureCollection={featureCollection}
        />
    );
}
