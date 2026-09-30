import {Config} from '@remotion/cli/config';

// Idempotencia: renderizar dos veces sobrescribe la salida, no falla ni duplica.
Config.setOverwriteOutput(true);
