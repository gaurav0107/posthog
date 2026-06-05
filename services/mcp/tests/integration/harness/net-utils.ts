import { createServer } from 'node:net'

// Bind a Node TCP server to port 0 to get a free port, then release it. There's
// a small race vs hard-coded ports, but it keeps the harness parallel-safe.
// Used by the CF harnesses to know a worker's port up-front (workerd bakes
// `vars` in at boot, so the listener URL must be resolved before launch).
export async function reserveFreePort(): Promise<number> {
    return new Promise((resolve, reject) => {
        const server = createServer()
        server.unref()
        server.once('error', reject)
        server.listen(0, '127.0.0.1', () => {
            const address = server.address()
            if (typeof address === 'object' && address && 'port' in address) {
                const port = address.port
                server.close(() => resolve(port))
            } else {
                server.close(() => reject(new Error('Failed to read assigned port')))
            }
        })
    })
}
