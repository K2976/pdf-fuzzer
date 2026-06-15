"""AuthorProvider — dynamically generates author names based on privacy modes."""

from __future__ import annotations

import random
from typing import Literal

AuthorMode = Literal["anonymous", "random", "custom"]

# Anonymous organizational identities
ANONYMOUS_NAMES = [
    "Educational Content Team",
    "Knowledge Archive",
    "Study Materials Collection",
    "Learning Resources Group",
    "Academic Resource Foundation",
    "Curriculum Development Initiative",
    "Open Learning Collective",
    "Instructional Design Group",
]

# 500 professional random author names
RANDOM_NAMES = [
    "Alex Carter", "Morgan Reed", "Jordan Hayes", "Taylor Brooks", "Riley Bennett",
    "Casey Parker", "Jamie Foster", "Avery Mitchell", "Quinn Sullivan", "Reese Morgan",
    "Cameron Bell", "Peyton Collins", "Harper Brooks", "Rowan Ellis", "Blake Harrison",
    "Drew Marshall", "Ellis Fisher", "Finley Cooper", "Hayden Grant", "Kendall Wright",
    "Logan Scott", "Micah Price", "Parker Rivera", "Skyler Turner", "Sloan Phillips",
    "Spencer Kelly", "Tatum Martinez", "Emery Clark", "Dakota Ramirez", "Charlie Brooks",
    "Bailey Richardson", "Dallas Powell", "Devin Barnes", "Elliott Hughes", "Frankie Watson",
    "Jesse Simmons", "Jody Perry", "Kerry Jenkins", "Lane Foster", "Lee Bryant",
    "Marion Henderson", "Noel Long", "Pat Patterson", "Robin Hughes", "Rory Griffin",
    "Sam Hayes", "Shannon Diaz", "Sidney Wood", "Terry Adams", "Tracy Nelson",
    "Valerie Scott", "Whitney Mitchell", "Ash Carter", "August Perez", "Billie Roberts",
    "Bobbie Green", "Brett Evans", "Carey Kelly", "Cassidy Cooper", "Chris Rivera",
    "Corey Sanders", "Dale Price", "Dana Ross", "Dane Powell", "Dustin Russell",
    "Frankie Foster", "Gale Murphy", "Gene Bailey", "Harley Cox", "Jackie Ward",
    "Jamie Baker", "Jan Howard", "Jean Reed", "Jerry Torres", "Jimmie Ramirez",
    "Jo Richardson", "Johnnie Brooks", "Kelly Wood", "Kerry Hughes", "Kim Sanders",
    "Leslie Price", "Lynn Bennett", "Marion Sullivan", "Max Mitchell", "Mickey Carter",
    "Nicky Morgan", "Pat Collins", "Rene Hayes", "Robbie Kelly", "Ronnie Foster",
    "Rory Griffin", "Sandy Rivera", "Shawn Parker", "Shelby Turner", "Stacy Phillips",
    "Terry Adams", "Toby Nelson", "Tommie Scott", "Tony Diaz", "Tracy Wood",
    "Valerie Martinez", "Vic Clark", "Willie Ramirez", "Aiden Brooks", "Caleb Richardson",
    "Elijah Powell", "Ethan Barnes", "Gabriel Hughes", "Isaac Watson", "Jacob Simmons",
    "Julian Perry", "Levi Jenkins", "Lucas Foster", "Mason Bryant", "Matthew Henderson",
    "Nathan Long", "Noah Patterson", "Oliver Hughes", "Owen Griffin", "Samuel Hayes",
    "Sebastian Diaz", "Thomas Wood", "Wyatt Adams", "Abigail Nelson", "Amelia Scott",
    "Aria Mitchell", "Ava Carter", "Chloe Perez", "Elizabeth Roberts", "Ella Green",
    "Emily Evans", "Evelyn Kelly", "Grace Cooper", "Harper Rivera", "Isabella Sanders",
    "Layla Price", "Lily Ross", "Madison Powell", "Mia Russell", "Mila Foster",
    "Penelope Murphy", "Riley Bailey", "Sofia Cox", "Victoria Ward", "Zoey Baker",
    "Adam Howard", "Alexander Reed", "Andrew Torres", "Anthony Ramirez", "Asher Richardson",
    "Benjamin Brooks", "Carter Wood", "Charles Hughes", "Christopher Sanders", "Daniel Price",
    "David Bennett", "Dylan Sullivan", "Ezra Mitchell", "Henry Carter", "Hunter Morgan",
    "Jack Collins", "Jackson Hayes", "James Kelly", "Jaxon Foster", "John Griffin",
    "Jonathan Rivera", "Joseph Parker", "Josiah Turner", "Lincoln Phillips", "Luke Adams",
    "Mateo Nelson", "Oliver Scott", "Ryan Diaz", "Theodore Wood", "William Martinez",
    "Addison Clark", "Allison Ramirez", "Anna Brooks", "Aubrey Richardson", "Audrey Powell",
    "Aurora Barnes", "Bella Hughes", "Brooklyn Watson", "Caroline Simmons", "Claire Perry",
    "Cora Jenkins", "Eleanor Foster", "Ellie Bryant", "Genesis Henderson", "Hannah Long",
    "Hazel Patterson", "Lucy Hughes", "Natalie Griffin", "Nova Hayes", "Paisley Diaz",
    "Samantha Wood", "Sarah Adams", "Savannah Nelson", "Skylar Scott", "Stella Mitchell",
    "Violet Carter", "Zoe Perez", "Aaron Roberts", "Adrian Green", "Angel Evans",
    "Austin Kelly", "Axel Cooper", "Brayden Rivera", "Brody Sanders", "Bryson Price",
    "Caleb Ross", "Cameron Powell", "Carson Russell", "Chase Foster", "Christian Murphy",
    "Colton Bailey", "Connor Cox", "Cooper Ward", "Declan Baker", "Dominic Howard",
    "Easton Reed", "Eli Torres", "Elias Ramirez", "Evan Richardson", "Everett Brooks",
    "Ezekiel Wood", "Gael Hughes", "Gavin Sanders", "Greyson Price", "Harrison Bennett",
    "Hudson Sullivan", "Ian Mitchell", "Isaiah Carter", "Jace Morgan", "Jameson Collins",
    "Jason Hayes", "Jaxson Kelly", "Jeremiah Foster", "Jocelyn Griffin", "Jose Rivera",
    "Joshua Parker", "Josiah Turner", "Landon Phillips", "Leonardo Adams", "Levi Nelson",
    "Lincoln Scott", "Logan Diaz", "Luca Wood", "Lucas Martinez", "Luke Clark",
    "Mason Ramirez", "Mateo Brooks", "Maverick Richardson", "Micah Powell", "Miles Barnes",
    "Nathan Hughes", "Nathaniel Watson", "Nicholas Simmons", "Nolan Perry", "Oliver Jenkins",
    "Owen Foster", "Parker Bryant", "Roman Henderson", "Rowan Long", "Ryder Patterson",
    "Samuel Hughes", "Santiago Griffin", "Sawyer Hayes", "Sebastian Diaz", "Silas Wood",
    "Theodore Adams", "Thomas Nelson", "Tyler Scott", "Vincent Mitchell", "Waylon Carter",
    "Weston Perez", "William Roberts", "Wyatt Green", "Xavier Evans", "Zachary Kelly",
    "Alice Cooper", "Alma Rivera", "Alva Sanders", "Amanda Price", "Amber Ross",
    "Amy Powell", "Ana Russell", "Angela Foster", "Anita Murphy", "Ann Bailey",
    "Anna Cox", "Anne Ward", "Annie Baker", "Antoinette Howard", "Ashley Reed",
    "Audrey Torres", "Barbara Ramirez", "Beatrice Richardson", "Becky Brooks", "Bernice Wood",
    "Bertha Hughes", "Bessie Sanders", "Bettie Price", "Betty Bennett", "Beulah Sullivan",
    "Beverly Mitchell", "Blanche Carter", "Bonnie Morgan", "Brenda Collins", "Carmen Hayes",
    "Carol Kelly", "Carole Foster", "Caroline Griffin", "Carolyn Rivera", "Carrie Parker",
    "Catherine Turner", "Celia Phillips", "Charlene Adams", "Charlotte Nelson", "Cheryl Scott",
    "Chloe Diaz", "Christina Wood", "Christine Martinez", "Cindy Clark", "Clara Ramirez",
    "Claudia Brooks", "Cleo Richardson", "Colleen Powell", "Connie Barnes", "Cora Hughes",
    "Courtney Watson", "Crystal Simmons", "Cynthia Perry", "Daisy Jenkins", "Dana Foster",
    "Darlene Bryant", "Dawn Henderson", "Deanna Long", "Debbie Patterson", "Deborah Hughes",
    "Debra Griffin", "Delia Hayes", "Della Diaz", "Delores Wood", "Denise Adams",
    "Diana Nelson", "Diane Scott", "Dixie Mitchell", "Dolores Carter", "Donna Perez",
    "Dora Roberts", "Doris Green", "Dorothea Evans", "Dorothy Kelly", "Edith Cooper",
    "Edna Rivera", "Eileen Sanders", "Elaine Price", "Eleanor Ross", "Elena Powell",
    "Elinor Russell", "Eliza Foster", "Elizabeth Murphy", "Ella Bailey", "Ellen Cox",
    "Elsie Ward", "Elvira Baker", "Emily Howard", "Emma Reed", "Enid Torres",
    "Erica Ramirez", "Erma Richardson", "Ernestine Brooks", "Essie Wood", "Estelle Hughes",
    "Esther Sanders", "Ethel Price", "Etta Bennett", "Eugenia Sullivan", "Eula Mitchell",
    "Eunice Carter", "Eva Morgan", "Evangeline Collins", "Evelyn Hayes", "Fannie Kelly",
    "Fay Foster", "Faye Griffin", "Flora Rivera", "Florence Parker", "Frances Turner",
    "Francine Phillips", "Freda Adams", "Frieda Nelson", "Gail Scott", "Geneva Diaz",
    "Genevieve Wood", "Georgia Martinez", "Geraldine Clark", "Gertrude Ramirez", "Gladys Brooks",
    "Glenda Richardson", "Gloria Powell", "Grace Barnes", "Gwendolyn Hughes", "Hannah Watson",
    "Harriet Simmons", "Hattie Perry", "Hazel Jenkins", "Helen Foster", "Henrietta Bryant",
    "Hilda Henderson", "Hope Long", "Ida Patterson", "Ila Hughes", "Imogene Griffin",
    "Inez Hayes", "Irene Diaz", "Iris Wood", "Irma Adams", "Isabel Nelson",
    "Jackie Scott", "Jacqueline Mitchell", "Jane Carter", "Janet Perez", "Janice Roberts",
    "Jean Green", "Jeanette Evans", "Jeanne Kelly", "Jennie Cooper", "Jennifer Rivera",
    "Jessie Sanders", "Jewel Price", "Jill Ross", "Joan Powell", "Joann Russell",
    "Joanne Foster", "Josephine Murphy", "Joy Bailey", "Joyce Cox", "Juanita Ward",
    "Judith Baker", "Judy Howard", "Julia Reed", "Julie Torres", "June Ramirez",
    "Karen Richardson", "Katherine Brooks", "Kathleen Wood", "Kathryn Hughes", "Katie Sanders",
    "Kay Price", "Kelly Bennett", "Kim Sullivan", "Kimberly Mitchell", "Kristin Carter",
    "Laura Morgan", "Laverne Collins", "Leah Hayes", "Lelia Kelly", "Lena Foster",
    "Leola Griffin", "Leonor Rivera", "Leslie Parker", "Lester Turner", "Letitia Phillips",
    "Lila Adams", "Lilian Nelson", "Lillian Scott", "Lillie Diaz", "Lily Wood",
    "Linda Martinez", "Lisa Clark", "Lizzie Ramirez", "Lois Brooks", "Lola Richardson",
    "Loretta Powell", "Lorraine Barnes", "Lottie Hughes", "Louise Watson", "Lucile Simmons",
    "Lucille Perry", "Lucy Jenkins", "Luella Foster", "Lula Bryant", "Lydia Henderson",
    "Mabel Long", "Madeline Patterson", "Mae Hughes", "Maggie Griffin", "Mamie Hayes",
    "Marcella Diaz", "Margaret Wood", "Margie Adams", "Marguerite Nelson", "Maria Scott",
    "Marian Mitchell", "Marie Carter", "Marilyn Perez", "Marion Roberts", "Marjorie Green",
    "Martha Evans", "Mary Kelly", "Matilda Cooper", "Mattie Rivera", "Maud Sanders",
    "Maude Price", "Maxine Ross", "May Powell", "Megan Russell", "Melba Foster",
    "Melinda Murphy", "Melissa Bailey", "Mildred Cox", "Minnie Ward", "Miriam Baker",
    "Mollie Howard", "Mona Reed", "Muriel Torres", "Myra Ramirez", "Myrtle Richardson",
    "Nancy Brooks", "Naomi Wood", "Natalie Hughes", "Nell Sanders", "Nellie Price",
    "Nettie Bennett", "Nina Sullivan", "Nola Mitchell", "Nora Carter", "Norma Morgan",
    "Olive Collins", "Ollie Hayes", "Opal Kelly", "Ora Foster", "Pamela Griffin",
    "Pansy Rivera", "Patricia Parker", "Patsy Turner", "Paula Phillips", "Pauline Adams",
    "Pearl Nelson", "Peggy Scott", "Penny Diaz", "Phyllis Wood", "Priscilla Martinez",
    "Rachel Clark", "Rebecca Ramirez", "Regina Brooks", "Renee Richardson", "Rhoda Powell",
    "Rita Barnes", "Roberta Hughes", "Rosa Watson", "Rosalie Simmons", "Rose Perry",
    "Rosemarie Jenkins", "Rosemary Foster", "Ruby Bryant", "Ruth Henderson", "Sadie Long",
    "Sallie Patterson", "Sally Hughes", "Samantha Griffin", "Sandra Hayes", "Sarah Diaz",
    "Shannon Wood", "Sharon Adams", "Sheila Nelson", "Shirley Scott", "Stella Mitchell",
    "Stephanie Carter", "Sue Perez", "Susan Roberts", "Susie Green", "Suzanne Evans",
    "Sylvia Kelly", "Tammy Cooper", "Teresa Rivera", "Thelma Sanders", "Theresa Price"
]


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
