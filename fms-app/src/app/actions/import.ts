'use server';

import prisma from "@/lib/prisma";
import { revalidatePath } from "next/cache";

export async function bulkCreateFields(farmId: string, fields: { name: string, size: number, geometry: string }[]) {
    if (!farmId || !fields.length) return { success: false, error: "Ungültige Daten" };

    try {
        await prisma.$transaction(
            fields.map(field =>
                prisma.field.create({
                    data: {
                        farmId,
                        name: field.name,
                        size: field.size,
                        geometry: field.geometry
                    }
                })
            )
        );

        revalidatePath(`/farms/${farmId}`);
        return { success: true };
    } catch (error: any) {
        console.error("[Import] Bulk Save Error:", error.message);
        return { success: false, error: error.message };
    }
}
