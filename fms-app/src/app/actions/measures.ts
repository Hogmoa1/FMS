'use server'

import prisma from '@/lib/prisma'
import { revalidatePath } from 'next/cache'

export async function getOrCreateCropYear(fieldId: string, year: number) {
    let cropYear = await prisma.cropYear.findFirst({
        where: { fieldId, year }
    })

    if (!cropYear) {
        cropYear = await prisma.cropYear.create({
            data: {
                fieldId,
                year,
                mainCrop: 'Unbekannt'
            }
        })
    }

    return cropYear
}

export async function createMeasure(formData: FormData) {
    const fieldId = formData.get('fieldId') as string
    const yearStr = formData.get('year') as string
    const year = parseInt(yearStr) || new Date().getFullYear()

    const cropYear = await getOrCreateCropYear(fieldId, year)

    const date = new Date(formData.get('date') as string)
    const type = formData.get('type') as string
    const product = formData.get('product') as string
    const amount = parseFloat(formData.get('amount') as string) || 0
    const unit = formData.get('unit') as string
    const n_total = parseFloat(formData.get('n_total') as string) || 0
    const n_available = parseFloat(formData.get('n_available') as string) || 0
    const p2o5 = parseFloat(formData.get('p2o5') as string) || 0
    const k2o = parseFloat(formData.get('k2o') as string) || 0
    const description = formData.get('description') as string

    await prisma.operation.create({
        data: {
            cropYearId: cropYear.id,
            date,
            type,
            product,
            amount,
            unit,
            n_total,
            n_available,
            p2o5,
            k2o,
            description
        }
    })

    revalidatePath('/')
    // Optional: Get farmId to revalidate specific path
    const field = await prisma.field.findUnique({ where: { id: fieldId }, select: { farmId: true } })
    if (field) {
        revalidatePath(`/farms/${field.farmId}`)
    }
}

export async function getNutrientBalance(fieldId: string, year: number) {
    const currentCropYear = await prisma.cropYear.findFirst({
        where: { fieldId, year },
        include: { ops: true }
    })

    const previousCropYear = await prisma.cropYear.findFirst({
        where: { fieldId, year: year - 1 }
    })

    const n_from_ops = currentCropYear?.ops.reduce((sum, op) => sum + (op.n_total || 0), 0) || 0
    const n_from_pre_crop = previousCropYear?.n_saldo_effect || 0

    return {
        n_total: n_from_ops + n_from_pre_crop,
        n_from_ops,
        n_from_pre_crop,
        p2o5: currentCropYear?.ops.reduce((sum, op) => sum + (op.p2o5 || 0), 0) || 0,
        k2o: currentCropYear?.ops.reduce((sum, op) => sum + (op.k2o || 0), 0) || 0,
    }
}

export async function updateCropYearEffect(fieldId: string, year: number, n_saldo_effect: number) {
    const cropYear = await getOrCreateCropYear(fieldId, year)

    await prisma.cropYear.update({
        where: { id: cropYear.id },
        data: { n_saldo_effect }
    })

    revalidatePath('/')
}
export async function updateCropYear(formData: FormData) {
    const id = formData.get('id') as string
    const mainCrop = formData.get('mainCrop') as string
    const variety = formData.get('variety') as string

    await prisma.cropYear.update({
        where: { id },
        data: {
            mainCrop,
            variety
        }
    })

    revalidatePath('/')
}
