'use server'

import prisma from '@/lib/prisma'
import { revalidatePath } from 'next/cache'
import { redirect } from 'next/navigation'

// --- FARM ACTIONS ---

export async function getFarms() {
    return await prisma.farm.findMany({
        orderBy: { createdAt: 'desc' },
    })
}

export async function createFarm(formData: FormData) {
    const name = formData.get('name') as string
    const lfbIs = formData.get('lfbIs') as string
    const address = formData.get('address') as string

    if (!name) throw new Error('Name is required')

    await prisma.farm.create({
        data: { name, lfbIs, address },
    })

    revalidatePath('/farms')
}

export async function updateFarm(id: string, formData: FormData) {
    const name = formData.get('name') as string
    const lfbIs = formData.get('lfbIs') as string
    const address = formData.get('address') as string

    await prisma.farm.update({
        where: { id },
        data: { name, lfbIs, address },
    })

    revalidatePath('/farms')
    revalidatePath(`/farms/${id}`)
    redirect(`/farms/${id}`)
}

export async function deleteFarm(id: string) {
    // Delete related fields first if not cascade
    await prisma.farm.delete({ where: { id } })
    revalidatePath('/farms')
    redirect('/farms')
}

// --- FIELD ACTIONS ---

export async function createField(formData: FormData) {
    const name = formData.get("name") as string;
    const size = parseFloat(formData.get("size") as string);
    const geometry = formData.get("geometry") as string;
    const farmId = formData.get("farmId") as string;

    if (!farmId || !name) throw new Error("Missing required fields");

    await prisma.field.create({
        data: {
            name,
            size: size || 0,
            geometry,
            farmId,
        },
    });

    revalidatePath("/farms/" + farmId);
    redirect("/farms/" + farmId);
}

export async function updateField(id: string, formData: FormData) {
    const name = formData.get("name") as string;
    const size = parseFloat(formData.get("size") as string);
    const farmId = formData.get("farmId") as string;

    await prisma.field.update({
        where: { id },
        data: { name, size: size || 0 },
    });

    revalidatePath("/farms/" + farmId);
}

export async function deleteField(id: string, farmId: string) {
    await prisma.field.delete({ where: { id } });
    revalidatePath("/farms/" + farmId);
}
