import axios from 'axios';

// Define strict types according to instruction constraints
type StackType = 'backend' | 'frontend';
type LevelType = 'debug' | 'info' | 'warn' | 'error' | 'fatal';
type PackageType = 
    | 'cache' | 'controller' | 'cron_job' | 'db' | 'domain' | 'handler' | 'repository' | 'route' | 'service' // backend only
    | 'api' | 'component' | 'hook' | 'page' | 'state' | 'style' // frontend only
    | 'auth' | 'config' | 'middleware' | 'utils'; // both

/**
 * Reusable Logging Middleware Function
 * Sends log events to the central evaluation-service log API.
 * 
 * @param stack - 'backend' or 'frontend'
 * @param level - severity level of the log
 * @param pkg - logical package/module originating the log
 * @param message - descriptive context message
 */
export const Log = async (
    stack: StackType, 
    level: LevelType, 
    pkg: PackageType, 
    message: string
): Promise<void> => {
    // Ideally this token is injected via environment variables
    const token = process.env.API_BEARER_TOKEN;

    if (!token) {
        console.warn("Log WARNING: API_BEARER_TOKEN is not set in environment.");
    }

    try {
        const response = await axios.post(
            'http://4.224.186.213/evaluation-service/logs',
            {
                stack: stack,
                level: level,
                package: pkg,
                message: message
            },
            {
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                }
            }
        );

        console.log(`[Log Sent] ID: ${response.data.logID}`);
    } catch (error: any) {
        // Fallback local logging if remote log server fails
        console.error(`[Log Failed] Could not send log to remote server: ${error.message}`);
        console.error(`[Original Log Details] ${stack} | ${level} | ${pkg} | ${message}`);
    }
};
