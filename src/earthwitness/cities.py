from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class City:
    name: str
    country: str
    lat: float
    lon: float
    continent: str
    landscape: str
    culture: str
    landmark: str
    city_aliases: tuple[str, ...] = ()
    country_aliases: tuple[str, ...] = ()


CITIES = (
    City("New York", "United States", 40.7128, -74.0060, "North America",
         "An Atlantic estuary surrounds several islands.",
         "A dense subway network runs beneath busy streets.",
         "A copper statue carrying a torch overlooks my harbor.",
         ("New York City", "NYC"), ("USA", "US", "United States of America", "U.S.A.", "U.S.")),

    City("San Francisco", "United States", 37.7749, -122.4194, "North America",
         "Cold ocean currents bring fog across steep hills.",
         "Cable cars climb streets lined with colorful houses.",
         "A famous orange suspension bridge crosses a narrow strait.",
         ("SF",), ("USA", "US", "United States of America", "U.S.A.", "U.S.")),

    City("Minneapolis", "United States", 44.9778, -93.2650, "North America",
         "Freshwater lakes and a major river shape my landscape.",
         "Winters can freeze the lakes into skating grounds.",
         "A neighboring capital and I form a famous pair of twin cities.",
         (), ("USA", "US", "United States of America", "U.S.A.", "U.S.")),

    City("Vancouver", "Canada", 49.2827, -123.1207, "North America",
         "Forested mountains rise beside a Pacific inlet.",
         "Sea planes and ferries connect coastal communities.",
         "A vast urban park sits beside a famous seawall."),

    City("Toronto", "Canada", 43.6532, -79.3832, "North America",
         "I sit beside an enormous freshwater lake.",
         "Streetcars pass through many multilingual neighborhoods.",
         "A very tall needle-shaped tower dominates my skyline."),

    City("Mexico City", "Mexico", 19.4326, -99.1332, "North America",
         "High mountains surround a former lake basin.",
         "Markets and ancient ruins share space with modern avenues.",
         "My old center was built over an island civilization.",
         ("Ciudad de México", "CDMX")),

    City("Havana", "Cuba", 23.1136, -82.3666, "North America",
         "Warm Caribbean water meets a long waterfront.",
         "Vintage cars and music fill colorful historic streets.",
         "A sweeping seawall is a favorite evening gathering place.",
         ("La Habana",)),

    City("Kingston", "Jamaica", 17.9712, -76.7936, "North America",
         "Mountains overlook a large natural Caribbean harbor.",
         "A globally influential musical rhythm grew in these streets.",
         "A famous reggae musician's former home is now a museum."),

    City("Panama City", "Panama", 8.9824, -79.5199, "North America",
         "Tropical forests meet the Pacific near a narrow land bridge.",
         "Shipping and international trade shape daily life.",
         "A nearby artificial waterway connects two great oceans.",
         ("Ciudad de Panamá",)),

    City("San José", "Costa Rica", 9.9281, -84.0907, "North America",
         "A high tropical valley lies among volcanic mountain ranges.",
         "Coffee cultivation shaped many nearby communities.",
         "An ornate national theater stands in the historic center.",
         ("San Jose",)),

    City("Rio de Janeiro", "Brazil", -22.9068, -43.1729, "South America",
         "Steep granite peaks rise directly beside Atlantic beaches.",
         "Samba and elaborate annual parades fill the streets.",
         "A monumental figure extends its arms above the coast.",
         ("Rio",), ("Brasil",)),

    City("São Paulo", "Brazil", -23.5505, -46.6333, "South America",
         "A sprawling metropolis covers a high inland plateau.",
         "Food traditions reflect generations of global immigration.",
         "A famous modern art museum stands on bright red supports.",
         ("Sao Paulo",), ("Brasil",)),

    City("Buenos Aires", "Argentina", -34.6037, -58.3816, "South America",
         "A broad river estuary meets a flat grassy plain.",
         "Dance halls preserve a dramatic partnered dance tradition.",
         "A tall white obelisk stands beside an exceptionally wide avenue."),

    City("Santiago", "Chile", -33.4489, -70.6693, "South America",
         "A long mountain range towers above a sheltered valley.",
         "Vineyards and ski slopes are both accessible from here.",
         "A hill with a large white religious statue overlooks the city."),

    City("Lima", "Peru", -12.0464, -77.0428, "South America",
         "I occupy a coastal desert beside a cool Pacific current.",
         "Fresh seafood cured with citrus is a local specialty.",
         "Clifftop parks overlook surf beaches beneath frequent gray skies."),

    City("Bogotá", "Colombia", 4.7110, -74.0721, "South America",
         "I rest on a high plateau close to the equator.",
         "Large streets regularly open to cyclists and pedestrians.",
         "A mountain sanctuary overlooks a historic district of colorful houses.",
         ("Bogota",)),

    City("Quito", "Ecuador", -0.1807, -78.4678, "South America",
         "Volcanic slopes enclose a narrow high-altitude valley.",
         "Historic churches and plazas occupy a preserved old town.",
         "A monument marking the equator lies just outside the city."),

    City("Montevideo", "Uruguay", -34.9011, -56.1645, "South America",
         "A wide estuary curves around a low coastal peninsula.",
         "People often carry a shared herbal drink and a thermos.",
         "A long waterfront promenade connects many urban beaches."),

    City("London", "United Kingdom", 51.5074, -0.1278, "Europe",
         "A tidal river winds through broad lowlands.",
         "Double-decker buses travel past centuries of architecture.",
         "A famous clock tower stands beside a riverside parliament.",
         (), ("UK", "U.K.", "Britain", "Great Britain", "England")),

    City("Paris", "France", 48.8566, 2.3522, "Europe",
         "A winding river divides a broad inland basin.",
         "Cafés and art museums line carefully planned boulevards.",
         "An iron lattice tower rises above a long public garden."),

    City("Rome", "Italy", 41.9028, 12.4964, "Europe",
         "Low hills surround an ancient river crossing.",
         "Archaeological remains appear among modern streets.",
         "A vast ancient amphitheater once hosted gladiatorial contests.",
         ("Roma",), ("Italia",)),

    City("Barcelona", "Spain", 41.3874, 2.1686, "Europe",
         "Hills border a densely populated Mediterranean coast.",
         "Distinctive modernist buildings decorate a regular street grid.",
         "An extraordinary basilica has been under construction for generations."),

    City("Lisbon", "Portugal", 38.7223, -9.1393, "Europe",
         "Steep hills descend to a wide Atlantic river estuary.",
         "Yellow trams climb narrow streets decorated with painted tiles.",
         "A historic defensive tower stands on the riverfront.",
         ("Lisboa",)),

    City("Amsterdam", "Netherlands", 52.3676, 4.9041, "Europe",
         "Low flat land is crossed by many artificial waterways.",
         "Bicycles are an everyday means of transportation.",
         "Concentric historic canals surround narrow gabled houses.",
         (), ("The Netherlands", "Holland")),

    City("Berlin", "Germany", 52.5200, 13.4050, "Europe",
         "Lakes and forests surround a low river plain.",
         "Industrial spaces have become galleries and music venues.",
         "Remnants of a wall recall decades of political division.",
         (), ("Deutschland",)),

    City("Reykjavík", "Iceland", 64.1466, -21.9426, "Europe",
         "Volcanic rock meets a cold North Atlantic bay.",
         "Geothermal energy heats homes and public swimming pools.",
         "A striking concrete church resembles columns of volcanic basalt.",
         ("Reykjavik",)),

    City("Athens", "Greece", 37.9838, 23.7275, "Europe",
         "Dry hills surround a basin near a Mediterranean gulf.",
         "Open-air cafés sit beside ancient archaeological sites.",
         "A marble temple crowns a rocky hill above the city."),

    City("Stockholm", "Sweden", 59.3293, 18.0686, "Europe",
         "Fresh water meets a sea through an island-filled passage.",
         "Ferries connect neighborhoods spread across many islands.",
         "A preserved seventeenth-century warship fills a dedicated museum."),

    City("Prague", "Czechia", 50.0755, 14.4378, "Europe",
         "A winding river passes between wooded hills.",
         "Historic squares and narrow lanes preserve medieval architecture.",
         "An astronomical clock draws crowds in the old town.",
         ("Praha",), ("Czech Republic",)),

    City("Cairo", "Egypt", 30.0444, 31.2357, "Africa",
         "A fertile river corridor cuts through an enormous desert.",
         "Markets and ancient religious buildings fill historic districts.",
         "Enormous stone pyramids rise just beyond the urban edge."),

    City("Marrakesh", "Morocco", 31.6295, -7.9811, "Africa",
         "An arid plain stretches toward high mountain peaks.",
         "Red walls enclose courtyards, gardens, and traditional markets.",
         "A central square transforms into a busy evening food market.",
         ("Marrakech",)),

    City("Nairobi", "Kenya", -1.2921, 36.8219, "Africa",
         "Highland grasslands extend close to the equator.",
         "Modern business districts lie near open savanna.",
         "Wild giraffes and rhinos live beside the urban skyline."),

    City("Cape Town", "South Africa", -33.9249, 18.4241, "Africa",
         "A mountainous peninsula reaches into the southern Atlantic.",
         "Vineyards and surf beaches lie within easy reach.",
         "A huge flat-topped mountain overlooks the waterfront."),

    City("Lagos", "Nigeria", 6.5244, 3.3792, "Africa",
         "Lagoons and barrier islands line a tropical Atlantic coast.",
         "A major film and contemporary music industry flourishes here.",
         "Long bridges connect busy islands with the mainland."),

    City("Addis Ababa", "Ethiopia", 8.9806, 38.7578, "Africa",
         "High mountain terrain keeps the tropical air relatively cool.",
         "Traditional coffee ceremonies are an important social ritual.",
         "A major continental diplomatic organization has its headquarters here."),

    City("Dakar", "Senegal", 14.7167, -17.4677, "Africa",
         "A peninsula reaches far west into the Atlantic.",
         "Colorful fishing boats and lively music shape coastal life.",
         "A large bronze monument stands on one of two volcanic hills."),

    City("Zanzibar City", "Tanzania", -6.1659, 39.2026, "Africa",
         "A tropical island faces a warm ocean near the mainland.",
         "Spice trading shaped the local food and architecture.",
         "An old stone quarter contains carved doors and winding alleys.",
         ("Zanzibar",)),

    City("Tokyo", "Japan", 35.6762, 139.6503, "Asia",
         "A vast coastal plain surrounds a Pacific bay.",
         "An exceptionally busy rail network connects dense neighborhoods.",
         "A famous crossing sends pedestrians in every direction.",
         (), ("Nippon", "Nihon")),

    City("Kyoto", "Japan", 35.0116, 135.7681, "Asia",
         "Forested mountains enclose an inland basin.",
         "Traditional wooden houses and seasonal gardens survive here.",
         "Thousands of vermilion gates climb a wooded shrine trail.",
         (), ("Nippon", "Nihon")),

    City("Seoul", "South Korea", 37.5665, 126.9780, "Asia",
         "A broad river flows between granite mountains.",
         "Royal palaces stand close to modern entertainment districts.",
         "A tall communications tower crowns a central forested hill.",
         (), ("Republic of Korea", "Korea")),

    City("Beijing", "China", 39.9042, 116.4074, "Asia",
         "Mountains protect the northern edge of a broad plain.",
         "Historic courtyard homes survive beside modern avenues.",
         "An enormous former imperial palace complex occupies the center.",
         ("Peking",), ("People's Republic of China",)),

    City("Shanghai", "China", 31.2304, 121.4737, "Asia",
         "A flat river delta reaches the western Pacific.",
         "Historic waterfront buildings face a futuristic skyline.",
         "A television tower with giant spheres rises beside the river.",
         (), ("People's Republic of China",)),

    City("Singapore", "Singapore", 1.3521, 103.8198, "Asia",
         "A humid tropical island lies near a major shipping strait.",
         "Hawker centers bring several culinary traditions together.",
         "Giant artificial trees light up beside a waterfront garden."),

    City("Bangkok", "Thailand", 13.7563, 100.5018, "Asia",
         "A low tropical river delta stretches toward a warm gulf.",
         "Canals, street food, and elaborate temples shape daily life.",
         "A riverside temple has a tall tower decorated with porcelain.",
         ("Krung Thep",)),

    City("Hanoi", "Vietnam", 21.0278, 105.8342, "Asia",
         "Lakes dot a humid river plain.",
         "Small stools and street kitchens fill an old trading quarter.",
         "A red pedestrian bridge reaches a temple on a central lake.",
         ("Ha Noi",), ("Viet Nam",)),

    City("Mumbai", "India", 19.0760, 72.8777, "Asia",
         "A dense peninsula faces a warm western sea.",
         "A major film industry and crowded suburban railways thrive here.",
         "A monumental stone arch stands beside the harbor.",
         ("Bombay",), ("Bharat",)),

    City("Hyderabad", "India", 17.3850, 78.4867, "Asia",
         "Ancient granite boulders rise across a dry inland plateau.",
         "A fragrant layered rice dish and a technology industry are famous here.",
         "A historic monument with four minarets stands among busy bazaars.",
         (), ("Bharat",)),

    City("New Delhi", "India", 28.6139, 77.2090, "Asia",
         "A wide river plain lies near the edge of an ancient ridge.",
         "Planned avenues sit beside much older market districts.",
         "A large ceremonial arch anchors a broad national avenue.",
         ("Delhi",), ("Bharat",)),

    City("Kathmandu", "Nepal", 27.7172, 85.3240, "Asia",
         "A high valley lies beneath an enormous mountain system.",
         "Temples and carved wooden courtyards occupy historic squares.",
         "A hilltop shrine with painted eyes overlooks the valley."),

    City("Dubai", "United Arab Emirates", 25.2048, 55.2708, "Asia",
         "Sand dunes approach a hot shallow gulf.",
         "Traditional trading boats still cross an urban creek.",
         "The world's tallest completed building rises above my skyline.",
         (), ("UAE", "U.A.E.", "Emirates")),

    City("Istanbul", "Turkey", 41.0082, 28.9784, "Asia and Europe",
         "A narrow strait connects two seas and divides two continents.",
         "Ferries carry commuters between continental shores.",
         "A vast historic dome has served several religious traditions.",
         ("Constantinople",), ("Türkiye", "Turkiye")),

    City("Jakarta", "Indonesia", -6.2088, 106.8456, "Asia",
         "A low tropical coastal plain lies on a densely populated island.",
         "Canals and modern towers share a sprawling urban landscape.",
         "A tall independence monument carries a golden flame."),

    City("Manila", "Philippines", 14.5995, 120.9842, "Asia",
         "A sheltered tropical bay faces west toward an island sea.",
         "Colorful shared vehicles travel through crowded streets.",
         "A historic walled quarter preserves a colonial fortress.",
         (), ("The Philippines",)),

    City("Sydney", "Australia", -33.8688, 151.2093, "Oceania",
         "A deeply indented Pacific harbor meets sandstone headlands.",
         "Ferries and surf beaches are part of everyday life.",
         "A waterfront performance venue resembles a cluster of white sails."),

    City("Melbourne", "Australia", -37.8136, 144.9631, "Oceania",
         "A river empties into a broad sheltered southern bay.",
         "Trams, coffee shops, and street art fill the city center.",
         "An enormous cricket ground stands beside leafy public parks."),

    City("Perth", "Australia", -31.9505, 115.8605, "Oceania",
         "A broad river meets a sunny western ocean coast.",
         "Long sandy beaches face the setting sun.",
         "A nearby island is famous for small, seemingly smiling marsupials."),

    City("Auckland", "New Zealand", -36.8509, 174.7645, "Oceania",
         "Volcanic cones rise between two large harbors.",
         "Sailing is unusually prominent in local recreation.",
         "A tall observation tower overlooks a narrow volcanic isthmus.",
         (), ("NZ", "Aotearoa")),

    City("Wellington", "New Zealand", -41.2866, 174.7756, "Oceania",
         "Steep hills surround a windy southern harbor.",
         "Film production and compact waterfront cafés thrive here.",
         "A red cable railway climbs toward a botanical garden.",
         (), ("NZ", "Aotearoa")),

    City("Suva", "Fiji", -18.1416, 178.4419, "Oceania",
         "Rainy tropical hills descend toward a sheltered island harbor.",
         "Ocean travel connects many scattered island communities.",
         "A large municipal market sells tropical roots and fresh seafood."),

    City("Honolulu", "United States", 21.3099, -157.8581, "Oceania",
         "Volcanic ridges overlook a warm central Pacific coast.",
         "Surfing and flower garlands are familiar parts of local culture.",
         "A distinctive volcanic crater overlooks a famous resort beach.",
         (), ("USA", "US", "United States of America", "U.S.A.", "U.S.")),
)
