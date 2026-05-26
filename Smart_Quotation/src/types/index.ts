export interface Quote {
    id: string;
    text: string;
    author: string;
}

export interface QuoteResponse {
    quotes: Quote[];
    total: number;
}