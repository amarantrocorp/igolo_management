import axios from 'axios';
import { Quote, QuoteResponse } from '../types';

const API_URL = 'https://api.example.com/quotes';

export const fetchQuotes = async (): Promise<Quote[]> => {
    try {
        const response = await axios.get<QuoteResponse>(API_URL);
        return response.data.quotes;
    } catch (error) {
        console.error('Error fetching quotes:', error);
        throw error;
    }
};