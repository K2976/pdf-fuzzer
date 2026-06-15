"""AuthorProvider — dynamically generates author names based on privacy modes."""

from __future__ import annotations

import random
from typing import Literal

AuthorMode = Literal["anonymous", "random", "custom"]

# ---------------------------------------------------------------------------
# 100 anonymous organizational identities
# ---------------------------------------------------------------------------
ANONYMOUS_NAMES = [
    "Educational Content Team",
    "Knowledge Archive",
    "Study Materials Collection",
    "Learning Resources Group",
    "Academic Resource Foundation",
    "Curriculum Development Initiative",
    "Open Learning Collective",
    "Instructional Design Group",
    "Digital Scholarship Center",
    "Global Education Network",
    "Academic Publishing Initiative",
    "Open Knowledge Foundation",
    "Learning Sciences Institute",
    "Educational Media Alliance",
    "Knowledge Systems Research",
    "Center for Teaching Innovation",
    "Applied Learning Lab",
    "Textbook Alternatives Project",
    "Academic Commons Collective",
    "Scholarly Resources Bureau",
    "Open Courseware Initiative",
    "Civic Education Project",
    "Community Learning Alliance",
    "Public Knowledge Network",
    "Free Curriculum Workshop",
    "Teaching Materials Archive",
    "Study Guide Collective",
    "Learning Pathways Project",
    "Educational Standards Bureau",
    "Academic Quality Board",
    "Open Pedagogy Lab",
    "Instructional Resources Center",
    "Knowledge Engineering Group",
    "Content Development Studio",
    "Research Publication Office",
    "Independent Scholars Network",
    "Educational Innovation Hub",
    "Academic Content Workshop",
    "Open Education Studio",
    "Study Resources Alliance",
    "Learning Design Collective",
    "Curriculum Content Bureau",
    "Teaching Excellence Center",
    "Scholarly Publishing Group",
    "Knowledge Curation Lab",
    "Academic Development Office",
    "Open Materials Project",
    "Student Resources Foundation",
    "Educational Standards Initiative",
    "Community Knowledge Base",
    "Learning Infrastructure Group",
    "Curriculum Innovation Lab",
    "Digital Learning Archive",
    "Open Textbook Collaborative",
    "Academic Enrichment Center",
    "Education Technology Alliance",
    "Knowledge Distribution Network",
    "Content Quality Assurance Team",
    "Research Education Institute",
    "Open Scholarship Bureau",
    "Instructional Media Group",
    "Learning Analytics Lab",
    "Curriculum Mapping Initiative",
    "Global Knowledge Collective",
    "Educational Assessment Office",
    "Academic Writing Center",
    "Open Access Publishing Team",
    "Study Skills Workshop",
    "Learning Outcomes Project",
    "Content Engineering Bureau",
    "Teaching Innovation Alliance",
    "Scholarly Communication Lab",
    "Educational Research Network",
    "Curriculum Design Studio",
    "Knowledge Management Office",
    "Open Resources Collaborative",
    "Academic Support Center",
    "Digital Pedagogy Group",
    "Learning Frameworks Initiative",
    "Content Standards Bureau",
    "Instructional Quality Team",
    "Education Policy Institute",
    "Knowledge Transfer Lab",
    "Open Curriculum Alliance",
    "Academic Programs Office",
    "Study Methods Workshop",
    "Learning Engagement Center",
    "Curriculum Evaluation Board",
    "Educational Systems Group",
    "Knowledge Architecture Lab",
    "Content Delivery Network",
    "Teaching Resources Alliance",
    "Scholarly Analysis Bureau",
    "Educational Development Office",
    "Open Learning Studio",
    "Academic Research Collective",
    "Digital Content Workshop",
    "Learning Solutions Institute",
    "Curriculum Resources Bureau",
    "Knowledge Foundation Project",
]

# ---------------------------------------------------------------------------
# 1000 random professional author names
# ---------------------------------------------------------------------------
_FIRST_NAMES = [
    "Aaron", "Abigail", "Adam", "Adrian", "Aiden", "Alexa", "Alexander", "Alice",
    "Allison", "Amanda", "Amber", "Amelia", "Andrea", "Andrew", "Angela", "Anna",
    "Anthony", "Aria", "Ariana", "Asher", "Ashley", "Aubrey", "Audrey", "Aurora",
    "Austin", "Avery", "Axel", "Bailey", "Barbara", "Beatrice", "Bella", "Benjamin",
    "Blake", "Bradley", "Brandon", "Brayden", "Brenda", "Brian", "Brianna", "Brody",
    "Brooke", "Bryson", "Caleb", "Cameron", "Camila", "Caroline", "Carson", "Carter",
    "Casey", "Catherine", "Cecilia", "Charles", "Charlotte", "Chase", "Chelsea",
    "Chloe", "Christian", "Christina", "Christopher", "Claire", "Clara", "Colton",
    "Connor", "Cooper", "Cora", "Corey", "Courtney", "Crystal", "Cynthia", "Daisy",
    "Dakota", "Dale", "Dana", "Daniel", "Daphne", "Daria", "David", "Dawn", "Dean",
    "Deborah", "Declan", "Delaney", "Delilah", "Denise", "Derek", "Diana", "Diane",
    "Dominic", "Donald", "Dorothy", "Drew", "Dylan", "Easton", "Edward", "Elaina",
    "Eleanor", "Eli", "Elias", "Elijah", "Elizabeth", "Ella", "Ellen", "Elliott",
    "Eloise", "Emery", "Emily", "Emma", "Emmett", "Eric", "Erica", "Ethan", "Eva",
    "Evan", "Evelyn", "Everett", "Ezekiel", "Ezra", "Faith", "Felicity", "Fiona",
    "Finley", "Florence", "Frances", "Francisco", "Frank", "Frederick", "Gabriel",
    "Gabriella", "Gael", "Garrett", "Gavin", "Gemma", "Genevieve", "George",
    "Georgia", "Grace", "Graham", "Grant", "Gregory", "Greyson", "Griffin", "Hailey",
    "Hannah", "Harley", "Harper", "Harrison", "Harvey", "Hayden", "Hazel", "Heather",
    "Helen", "Henry", "Holden", "Holly", "Hope", "Hudson", "Hunter", "Ian", "Iris",
    "Isaac", "Isabella", "Isaiah", "Ivy", "Jace", "Jack", "Jackson", "Jacob",
    "Jacqueline", "Jade", "Jake", "James", "Jamie", "Jane", "Janet", "Jasmine",
    "Jason", "Jaxon", "Jaxson", "Jayden", "Jeanette", "Jennifer", "Jeremiah",
    "Jeremy", "Jesse", "Jessica", "Jillian", "Jocelyn", "Joel", "John", "Jonah",
    "Jonathan", "Jordan", "Jose", "Joseph", "Joshua", "Josiah", "Joy", "Judith",
    "Julia", "Julian", "Juliana", "Julie", "Justin", "Kaden", "Karen", "Katherine",
    "Kathryn", "Katie", "Kayden", "Kaylee", "Keith", "Kelly", "Kendall", "Kennedy",
    "Kenneth", "Kevin", "Kimberly", "Kingston", "Kinsley", "Kyle", "Kylie", "Lana",
    "Landon", "Laura", "Lauren", "Lawrence", "Layla", "Leah", "Leilani", "Leo",
    "Leon", "Leonardo", "Leslie", "Levi", "Liam", "Lila", "Lillian", "Lily",
    "Lincoln", "Linda", "Lisa", "Logan", "Lola", "London", "Lorraine", "Louis",
    "Luca", "Lucas", "Lucia", "Lucy", "Luke", "Luna", "Lydia", "Mackenzie",
    "Madeline", "Madison", "Maeve", "Margaret", "Maria", "Mariana", "Marie",
    "Mario", "Marjorie", "Mark", "Marlene", "Martha", "Martin", "Mary", "Mason",
    "Mateo", "Matthew", "Maverick", "Max", "Maya", "Megan", "Melanie", "Melissa",
    "Melody", "Mia", "Micah", "Michael", "Michelle", "Miguel", "Mila", "Miles",
    "Miriam", "Monica", "Morgan", "Mya", "Naomi", "Natalia", "Natalie", "Nathan",
    "Nathaniel", "Neil", "Nicholas", "Nicole", "Nina", "Noah", "Nolan", "Nora",
    "Nova", "Olive", "Oliver", "Olivia", "Omar", "Oscar", "Owen", "Paige",
    "Paisley", "Pamela", "Parker", "Patricia", "Patrick", "Paul", "Peyton",
    "Philip", "Phoebe", "Piper", "Quinn", "Rachel", "Raymond", "Reagan", "Rebecca",
    "Reese", "Regina", "Renee", "Rhett", "Richard", "Riley", "Robert", "Robin",
    "Roman", "Ronald", "Rosalie", "Rose", "Rowan", "Ruby", "Russell", "Ruth",
    "Ryan", "Ryder", "Sabrina", "Sadie", "Samantha", "Samuel", "Sandra", "Santiago",
    "Sarah", "Savannah", "Sawyer", "Scarlett", "Scott", "Sean", "Sebastian",
    "Serenity", "Shannon", "Sharon", "Shelby", "Sierra", "Silas", "Simon",
    "Skyler", "Sloan", "Sofia", "Sophie", "Spencer", "Stanley", "Stella",
    "Stephanie", "Stephen", "Steven", "Sylvia", "Tatum", "Taylor", "Teresa",
    "Theodore", "Thomas", "Timothy", "Travis", "Trevor", "Trinity", "Tyler",
    "Valentina", "Valerie", "Vanessa", "Vera", "Veronica", "Victor", "Victoria",
    "Vincent", "Violet", "Virginia", "Vivian", "Walter", "Weston", "Whitney",
    "Willow", "Wyatt", "Xavier", "Zachary", "Zander", "Zara", "Zoe",
]

_LAST_NAMES = [
    "Adams", "Allen", "Anderson", "Armstrong", "Arnold", "Atkinson", "Bailey",
    "Baker", "Baldwin", "Banks", "Barker", "Barnes", "Barrett", "Barton", "Bell",
    "Bennett", "Bishop", "Blair", "Blake", "Bolton", "Bond", "Booth", "Bradley",
    "Brady", "Brooks", "Brown", "Bryant", "Burke", "Burns", "Burton", "Butler",
    "Caldwell", "Campbell", "Cannon", "Carey", "Carpenter", "Carroll", "Carson",
    "Carter", "Chambers", "Chandler", "Chapman", "Chen", "Clark", "Clarke",
    "Clayton", "Cole", "Coleman", "Collins", "Connolly", "Cook", "Cooper", "Cox",
    "Craig", "Crawford", "Cross", "Cruz", "Cunningham", "Curtis", "Daniels",
    "Davidson", "Davies", "Davis", "Dawson", "Dean", "Dennis", "Diaz", "Dixon",
    "Douglas", "Drake", "Duncan", "Dunn", "Edwards", "Elliott", "Ellis", "Evans",
    "Farmer", "Ferguson", "Fernandez", "Fisher", "Fletcher", "Floyd", "Ford",
    "Foster", "Fox", "Francis", "Franklin", "Freeman", "Fuller", "Garcia",
    "Gardner", "Garrett", "Gibson", "Gilbert", "Gomez", "Gonzalez", "Gordon",
    "Graham", "Grant", "Gray", "Green", "Greene", "Gregory", "Griffin", "Griffith",
    "Grimes", "Gutierrez", "Hale", "Hall", "Hamilton", "Hammond", "Hansen",
    "Hardy", "Harper", "Harris", "Harrison", "Hart", "Harvey", "Hawkins", "Hayes",
    "Henderson", "Henry", "Hernandez", "Hicks", "Hill", "Hoffman", "Holland",
    "Holmes", "Hopkins", "Howard", "Hudson", "Hughes", "Hunt", "Hunter",
    "Hutchinson", "Jackson", "James", "Jenkins", "Jensen", "Jimenez", "Johnson",
    "Johnston", "Jones", "Jordan", "Kang", "Kaur", "Keller", "Kelly", "Kennedy",
    "Kent", "Kerr", "Khan", "Kim", "King", "Knight", "Kumar", "Lambert",
    "Lancaster", "Lane", "Larson", "Lawrence", "Lee", "Lewis", "Li", "Lin",
    "Little", "Lloyd", "Long", "Lopez", "Lowe", "Lucas", "Lynch", "Mack",
    "Maldonado", "Malik", "Manning", "Marshall", "Martin", "Martinez", "Mason",
    "Matthews", "Maxwell", "McCarthy", "McDonald", "McDowell", "McGrath",
    "McKenzie", "McLaughlin", "Medina", "Mendoza", "Meyer", "Miles", "Miller",
    "Mills", "Mitchell", "Monroe", "Montgomery", "Moore", "Morales", "Morgan",
    "Morris", "Morrison", "Moss", "Murphy", "Murray", "Myers", "Nash", "Nelson",
    "Newman", "Newton", "Nguyen", "Nichols", "Noble", "Nolan", "Norris",
    "Obrien", "Olsen", "Ortega", "Ortiz", "Osborne", "Owen", "Page", "Palmer",
    "Park", "Parker", "Parsons", "Patel", "Patterson", "Payne", "Pearson",
    "Pena", "Perez", "Perry", "Peters", "Peterson", "Phillips", "Pierce", "Pope",
    "Porter", "Powell", "Powers", "Price", "Quinn", "Ramirez", "Ramos", "Randall",
    "Ray", "Reed", "Reeves", "Reid", "Reyes", "Reynolds", "Rhodes", "Rice",
    "Richards", "Richardson", "Riley", "Rivera", "Roberts", "Robertson",
    "Robinson", "Rodriguez", "Rogers", "Romero", "Rose", "Ross", "Rowe", "Ruiz",
    "Russell", "Ryan", "Sanchez", "Sanders", "Santos", "Schmidt", "Schneider",
    "Scott", "Shah", "Shannon", "Sharp", "Shaw", "Shelton", "Sherman", "Silva",
    "Simmons", "Simon", "Simpson", "Singh", "Smith", "Snyder", "Solomon",
    "Spencer", "Stafford", "Stanley", "Steele", "Stephens", "Stevens", "Stewart",
    "Stone", "Strickland", "Sullivan", "Summers", "Sutton", "Swanson", "Tate",
    "Taylor", "Thomas", "Thompson", "Thornton", "Todd", "Torres", "Tucker",
    "Turner", "Underwood", "Valdez", "Vargas", "Vasquez", "Vaughn", "Wade",
    "Wagner", "Walker", "Wallace", "Walsh", "Walton", "Wang", "Ward", "Warren",
    "Washington", "Watkins", "Watson", "Webb", "Weber", "Webster", "Wells",
    "West", "Wheeler", "White", "Wilkins", "Williams", "Williamson", "Willis",
    "Wilson", "Wolfe", "Wong", "Wood", "Woods", "Wright", "Wu", "Yang",
    "Young", "Zhang",
]

# Pre-generate 1000 unique random author combinations
random.seed(42)  # Deterministic seed for reproducible builds
RANDOM_NAMES: list[str] = []
_seen: set[str] = set()
for _first in _FIRST_NAMES:
    for _last in _LAST_NAMES:
        name = f"{_first} {_last}"
        if name not in _seen:
            _seen.add(name)
            RANDOM_NAMES.append(name)
            if len(RANDOM_NAMES) >= 1000:
                break
    if len(RANDOM_NAMES) >= 1000:
        break

# Shuffle so that sampling is more varied
random.shuffle(RANDOM_NAMES)


class AuthorProvider:
    """Provides author names based on privacy requirements."""

    @classmethod
    def get_author(
        cls,
        mode: AuthorMode = "anonymous",
        custom_name: str | None = None,
        seed: int | None = None,
    ) -> str:
        """Get an author name based on the specified mode.

        Args:
            mode: 'anonymous', 'random', or 'custom'.
            custom_name: Required if mode is 'custom'.
            seed: Optional seed for deterministic randomness.

        Returns:
            A string representing the author.
        """
        if mode == "custom":
            if not custom_name or not custom_name.strip():
                raise ValueError("custom_name must be provided when mode is 'custom'")
            return custom_name.strip()

        rng = random.Random(seed) if seed is not None else random.Random()

        if mode == "random":
            return rng.choice(RANDOM_NAMES)

        # Default to anonymous
        return rng.choice(ANONYMOUS_NAMES)
