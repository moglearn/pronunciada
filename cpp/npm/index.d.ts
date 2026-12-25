export declare const LANGUAGES: readonly string[];
/** Empty since 1.6.0: no language of LANGUAGES is less tested than the others. */
export declare const EXPERIMENTAL: readonly string[];
export declare const FILES: string;

export interface ScorerOptions {
  /** One of LANGUAGES. Required unless `bundle` is given as bytes. */
  lang?: string;
  /** URL or bytes of the speech model (52 MB). Default: FILES + "model.onnx". */
  model?: string | Uint8Array | ArrayBuffer;
  /** URL or bytes of the language file (4 to 18 MB). Default: FILES + "pronunciada-<lang>.bin". */
  bundle?: string | Uint8Array | ArrayBuffer;
  onProgress?: (p: { url: string; loaded: number; total: number }) => void;
  /** Where pronunciada-module.wasm is, if your bundler moves it. */
  locateFile?: (name: string) => string;
}

export interface PhoneScore { ipa: string; prob: number; start: number; end: number; [key: string]: unknown }
export interface SyllableScore { prob: number | null; start: number; end: number; [key: string]: unknown }
export interface WordScore {
  text: string;
  /** 0 to 1. */
  prob: number;
  /** Seconds from the start of the recording. */
  start: number;
  end: number;
  /** The word was not said. */
  omitted: boolean;
  sounds_prob: number | null;
  /** Null where the language or the word has none. */
  tone_prob?: number | null;
  stress_prob?: number | null;
  length_prob?: number | null;
  phones: PhoneScore[];
  syllables?: SyllableScore[];
  [key: string]: unknown;
}
export interface SentenceScore {
  prob: number;
  scores: { total: number; [part: string]: number | null };
  completeness: number;
  strictness: number;
  warnings: string[];
  words: WordScore[];
  [key: string]: unknown;
}
/** The parts of a browser AudioBuffer that to16k reads. */
export interface AudioBufferLike {
  readonly sampleRate: number;
  readonly numberOfChannels: number;
  readonly duration: number;
  getChannelData(channel: number): Float32Array;
}

export interface Scorer {
  readonly language: string;
  /** samples: mono, 16 kHz, up to 60 seconds. target: the output of pronunciada.core.phones_for in Python. */
  score(samples: Float32Array, target: object | string, strictness?: number): SentenceScore;
  free(): void;
}

export declare function createScorer(options?: ScorerOptions): Promise<Scorer>;
export declare function to16k(audioBuffer: AudioBufferLike): Promise<Float32Array>;
