export interface Airport {
  code: string;
  city: string;
  name: string;
  country: string;
}

// prettier-ignore
const rows: [string, string, string, string][] = [
  ["LHR", "London", "Heathrow", "United Kingdom"],
  ["LGW", "London", "Gatwick", "United Kingdom"],
  ["STN", "London", "Stansted", "United Kingdom"],
  ["MAN", "Manchester", "Manchester Airport", "United Kingdom"],
  ["EDI", "Edinburgh", "Edinburgh Airport", "United Kingdom"],
  ["BHX", "Birmingham", "Birmingham Airport", "United Kingdom"],
  ["DUB", "Dublin", "Dublin Airport", "Ireland"],
  ["MUC", "Munich", "Munich Airport", "Germany"],
  ["FRA", "Frankfurt", "Frankfurt Airport", "Germany"],
  ["BER", "Berlin", "Berlin Brandenburg", "Germany"],
  ["DUS", "Düsseldorf", "Düsseldorf Airport", "Germany"],
  ["HAM", "Hamburg", "Hamburg Airport", "Germany"],
  ["STR", "Stuttgart", "Stuttgart Airport", "Germany"],
  ["CGN", "Cologne", "Cologne Bonn Airport", "Germany"],
  ["NUE", "Nuremberg", "Nuremberg Airport", "Germany"],
  ["CDG", "Paris", "Charles de Gaulle", "France"],
  ["ORY", "Paris", "Orly", "France"],
  ["NCE", "Nice", "Côte d'Azur", "France"],
  ["LYS", "Lyon", "Saint-Exupéry", "France"],
  ["AMS", "Amsterdam", "Schiphol", "Netherlands"],
  ["BRU", "Brussels", "Brussels Airport", "Belgium"],
  ["ZRH", "Zurich", "Zurich Airport", "Switzerland"],
  ["GVA", "Geneva", "Geneva Airport", "Switzerland"],
  ["VIE", "Vienna", "Vienna International", "Austria"],
  ["FCO", "Rome", "Fiumicino", "Italy"],
  ["MXP", "Milan", "Malpensa", "Italy"],
  ["VCE", "Venice", "Marco Polo", "Italy"],
  ["MAD", "Madrid", "Barajas", "Spain"],
  ["BCN", "Barcelona", "El Prat", "Spain"],
  ["LIS", "Lisbon", "Humberto Delgado", "Portugal"],
  ["CPH", "Copenhagen", "Kastrup", "Denmark"],
  ["ARN", "Stockholm", "Arlanda", "Sweden"],
  ["OSL", "Oslo", "Gardermoen", "Norway"],
  ["HEL", "Helsinki", "Helsinki-Vantaa", "Finland"],
  ["KEF", "Reykjavík", "Keflavík International", "Iceland"],
  ["WAW", "Warsaw", "Chopin", "Poland"],
  ["PRG", "Prague", "Václav Havel", "Czechia"],
  ["BUD", "Budapest", "Ferenc Liszt", "Hungary"],
  ["ATH", "Athens", "Eleftherios Venizelos", "Greece"],
  ["IST", "Istanbul", "Istanbul Airport", "Türkiye"],
  ["SAW", "Istanbul", "Sabiha Gökçen", "Türkiye"],
  ["DXB", "Dubai", "Dubai International", "United Arab Emirates"],
  ["AUH", "Abu Dhabi", "Zayed International", "United Arab Emirates"],
  ["DOH", "Doha", "Hamad International", "Qatar"],
  ["MCT", "Muscat", "Muscat International", "Oman"],
  ["BAH", "Bahrain", "Bahrain International", "Bahrain"],
  ["KWI", "Kuwait City", "Kuwait International", "Kuwait"],
  ["RUH", "Riyadh", "King Khalid International", "Saudi Arabia"],
  ["JED", "Jeddah", "King Abdulaziz International", "Saudi Arabia"],
  ["AMM", "Amman", "Queen Alia International", "Jordan"],
  ["BEY", "Beirut", "Rafic Hariri International", "Lebanon"],
  ["TLV", "Tel Aviv", "Ben Gurion", "Israel"],
  ["CMB", "Colombo", "Bandaranaike International", "Sri Lanka"],
  ["HRI", "Hambantota", "Mattala Rajapaksa International", "Sri Lanka"],
  ["MLE", "Malé", "Velana International", "Maldives"],
  ["DEL", "Delhi", "Indira Gandhi International", "India"],
  ["BOM", "Mumbai", "Chhatrapati Shivaji Maharaj", "India"],
  ["MAA", "Chennai", "Chennai International", "India"],
  ["BLR", "Bengaluru", "Kempegowda International", "India"],
  ["HYD", "Hyderabad", "Rajiv Gandhi International", "India"],
  ["COK", "Kochi", "Cochin International", "India"],
  ["CCU", "Kolkata", "Netaji Subhas Chandra Bose", "India"],
  ["KHI", "Karachi", "Jinnah International", "Pakistan"],
  ["LHE", "Lahore", "Allama Iqbal International", "Pakistan"],
  ["ISB", "Islamabad", "Islamabad International", "Pakistan"],
  ["DAC", "Dhaka", "Hazrat Shahjalal International", "Bangladesh"],
  ["KTM", "Kathmandu", "Tribhuvan International", "Nepal"],
  ["SIN", "Singapore", "Changi", "Singapore"],
  ["KUL", "Kuala Lumpur", "Kuala Lumpur International", "Malaysia"],
  ["BKK", "Bangkok", "Suvarnabhumi", "Thailand"],
  ["SGN", "Ho Chi Minh City", "Tan Son Nhat", "Vietnam"],
  ["HAN", "Hanoi", "Noi Bai", "Vietnam"],
  ["CGK", "Jakarta", "Soekarno-Hatta", "Indonesia"],
  ["DPS", "Denpasar", "Ngurah Rai", "Indonesia"],
  ["MNL", "Manila", "Ninoy Aquino", "Philippines"],
  ["HKG", "Hong Kong", "Hong Kong International", "Hong Kong"],
  ["PEK", "Beijing", "Capital International", "China"],
  ["PVG", "Shanghai", "Pudong", "China"],
  ["CAN", "Guangzhou", "Baiyun International", "China"],
  ["TPE", "Taipei", "Taoyuan International", "Taiwan"],
  ["ICN", "Seoul", "Incheon International", "South Korea"],
  ["HND", "Tokyo", "Haneda", "Japan"],
  ["NRT", "Tokyo", "Narita", "Japan"],
  ["KIX", "Osaka", "Kansai", "Japan"],
  ["TAS", "Tashkent", "Tashkent International", "Uzbekistan"],
  ["ALA", "Almaty", "Almaty International", "Kazakhstan"],
  ["JFK", "New York", "John F. Kennedy", "United States"],
  ["EWR", "New York", "Newark Liberty", "United States"],
  ["BOS", "Boston", "Logan", "United States"],
  ["IAD", "Washington", "Dulles", "United States"],
  ["ORD", "Chicago", "O'Hare", "United States"],
  ["ATL", "Atlanta", "Hartsfield-Jackson", "United States"],
  ["MIA", "Miami", "Miami International", "United States"],
  ["DFW", "Dallas", "Dallas Fort Worth", "United States"],
  ["IAH", "Houston", "George Bush Intercontinental", "United States"],
  ["DEN", "Denver", "Denver International", "United States"],
  ["LAX", "Los Angeles", "Los Angeles International", "United States"],
  ["SFO", "San Francisco", "San Francisco International", "United States"],
  ["SEA", "Seattle", "Seattle-Tacoma", "United States"],
  ["YYZ", "Toronto", "Pearson International", "Canada"],
  ["YUL", "Montreal", "Trudeau International", "Canada"],
  ["YVR", "Vancouver", "Vancouver International", "Canada"],
  ["YYC", "Calgary", "Calgary International", "Canada"],
  ["YOW", "Ottawa", "Macdonald-Cartier", "Canada"],
  ["MEX", "Mexico City", "Benito Juárez", "Mexico"],
  ["CUN", "Cancún", "Cancún International", "Mexico"],
  ["PTY", "Panama City", "Tocumen", "Panama"],
  ["GRU", "São Paulo", "Guarulhos", "Brazil"],
  ["GIG", "Rio de Janeiro", "Galeão", "Brazil"],
  ["EZE", "Buenos Aires", "Ezeiza", "Argentina"],
  ["SCL", "Santiago", "Arturo Merino Benítez", "Chile"],
  ["BOG", "Bogotá", "El Dorado", "Colombia"],
  ["LIM", "Lima", "Jorge Chávez", "Peru"],
  ["CAI", "Cairo", "Cairo International", "Egypt"],
  ["ADD", "Addis Ababa", "Bole International", "Ethiopia"],
  ["NBO", "Nairobi", "Jomo Kenyatta", "Kenya"],
  ["DAR", "Dar es Salaam", "Julius Nyerere", "Tanzania"],
  ["JNB", "Johannesburg", "O. R. Tambo", "South Africa"],
  ["CPT", "Cape Town", "Cape Town International", "South Africa"],
  ["LOS", "Lagos", "Murtala Muhammed", "Nigeria"],
  ["ABV", "Abuja", "Nnamdi Azikiwe", "Nigeria"],
  ["ACC", "Accra", "Kotoka International", "Ghana"],
  ["CMN", "Casablanca", "Mohammed V", "Morocco"],
  ["TUN", "Tunis", "Tunis-Carthage", "Tunisia"],
  ["DSS", "Dakar", "Blaise Diagne", "Senegal"],
  ["MRU", "Mauritius", "Sir Seewoosagur Ramgoolam", "Mauritius"],
  ["SEZ", "Mahé", "Seychelles International", "Seychelles"],
  ["SYD", "Sydney", "Kingsford Smith", "Australia"],
  ["MEL", "Melbourne", "Tullamarine", "Australia"],
  ["BNE", "Brisbane", "Brisbane Airport", "Australia"],
  ["PER", "Perth", "Perth Airport", "Australia"],
  ["ADL", "Adelaide", "Adelaide Airport", "Australia"],
  ["AKL", "Auckland", "Auckland Airport", "New Zealand"],
  ["CHC", "Christchurch", "Christchurch Airport", "New Zealand"],
  ["NAN", "Nadi", "Nadi International", "Fiji"],
];

export const AIRPORTS: Airport[] = rows.map(([code, city, name, country]) => ({ code, city, name, country }));

const BY_CODE = new Map(AIRPORTS.map((a) => [a.code, a]));
export const findAirport = (code: string) => BY_CODE.get(code);
export const cityOf = (code: string) => BY_CODE.get(code)?.city ?? code;

const normalise = (s: string) => s.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();

/** Exact code first, then code, city and country prefixes, then any match. */
export function searchAirports(query: string, localName: (code: string) => string, limit = 8): Airport[] {
  const q = normalise(query.trim());
  if (!q) return ["LHR", "JFK", "SIN", "DXB", "MUC", "CMB", "YYZ", "SYD"].map((c) => BY_CODE.get(c)!);
  const rank = (a: Airport) => {
    const code = a.code.toLowerCase();
    const cities = [normalise(a.city), normalise(localName(a.code))];
    if (code === q) return 0;
    if (cities.some((c) => c.startsWith(q))) return 1;
    if (code.startsWith(q)) return 2;
    if (normalise(a.country).startsWith(q)) return 3;
    return [...cities, normalise(a.name), normalise(a.country)].some((c) => c.includes(q)) ? 4 : 5;
  };
  return AIRPORTS.map((a) => [rank(a), a] as const).filter(([r]) => r < 5)
    .sort((a, b) => a[0] - b[0]).slice(0, limit).map(([, a]) => a);
}
