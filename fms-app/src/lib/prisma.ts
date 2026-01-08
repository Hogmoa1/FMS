import { PrismaClient } from '@prisma/client'
import { PrismaLibSql } from '@prisma/adapter-libsql'
import { createClient } from '@libsql/client'
// Force load env if not loaded
import 'dotenv/config'

const prismaClientSingleton = () => {
    const url = process.env.DATABASE_URL
    console.log('Initializing Prisma Client with URL:', url)

    if (!url) {
        console.warn('DATABASE_URL missing, falling back to hardcoded dev.db')
        // fallback for debugging
    }
    const connectionUrl = url || "file:./dev.db"

    // PrismaLibSql in this version expects the config object, not the client instance
    const adapter = new PrismaLibSql({
        url: connectionUrl
    })

    return new PrismaClient({ adapter })
}

declare global {
    var prismaGlobal: undefined | ReturnType<typeof prismaClientSingleton>
}

const prisma = globalThis.prismaGlobal ?? prismaClientSingleton()

export default prisma

if (process.env.NODE_ENV !== 'production') globalThis.prismaGlobal = prisma
