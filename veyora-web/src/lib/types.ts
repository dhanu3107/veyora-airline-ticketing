export type BookingStatus = "PENDING_PAYMENT" | "PAYMENT_VERIFIED" | "TICKET_ISSUED";

export interface Segment {
  flight_number: string;
  origin: string;
  destination: string;
  depart_time: string;
  arrive_time: string;
  duration_minutes: number;
}

export interface FlightOffer {
  offer_id: string;
  offer_token: string;
  airline: string;
  airline_code: string;
  origin: string;
  destination: string;
  depart_time: string;
  arrive_time: string;
  stops: number;
  baggage: string;
  checked_kg: number | null;
  is_student: boolean;
  flight_numbers: string[];
  segments: Segment[];
  layovers: { airport: string; duration_minutes: number }[];
  duration_minutes: number;
  final_price: number;
  currency: string;
}

export interface SearchResponse {
  data_mode: "DEMO_PORTFOLIO" | "DUFFEL_SANDBOX";
  count: number;
  offers: FlightOffer[];
}

export interface Confirmation {
  reference_code: string;
  status: BookingStatus;
  airline: string;
  flight_numbers: string[];
  route: string;
  departure_date: string;
  baggage: string;
  passengers: number;
  return_date: string | null;
  return_airline: string | null;
  return_flight_numbers: string[];
  final_price: number;
  currency: string;
  payment_instructions: {
    method: string;
    beneficiary: string;
    payment_reference: string;
    amount: number;
    currency: string;
    notice: string;
  };
}

export interface TrackResult {
  reference_code: string;
  status: BookingStatus;
  airline: string;
  route: string;
  departure_date: string;
  baggage: string;
  pnr_code: string | null;
  name_matched: boolean | null;
}

export interface AdminBooking {
  id: number;
  reference_code: string;
  customer_name: string;
  email: string;
  whatsapp: string;
  airline: string;
  route: string;
  departure_date: string;
  baggage: string;
  base_price: number;
  final_price: number;
  currency: string;
  status: BookingStatus;
  pnr_code: string;
  created_at: string;
}

export interface AdminSettings {
  markup_type: "flat" | "percent";
  markup_value: number;
  data_mode: "DEMO_PORTFOLIO" | "DUFFEL_SANDBOX";
  duffel_configured: boolean;
}
