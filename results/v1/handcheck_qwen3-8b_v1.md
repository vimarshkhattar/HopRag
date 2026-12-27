# Extraction hand-check — qwen3:8b

Mark each relation ✅ correct / ❌ wrong / ⚠️ arguable.
Relation precision = ✅ / (✅ + ❌).

## 1. Royal Flash (film)

> Royal Flash is a 1975 film based on George MacDonald Fraser's second Flashman novel, "Royal Flash". It stars Malcolm McDowell as Flashman. Additionally, Oliver Reed appeared in the role of Otto von Bismarck, Alan Bates as Rudi von Sternberg, and Florinda Bolkan played Lola Montez. Fraser wrote the screenplay and the film was directed by Richard Lester.

**Entities:** `Royal Flash` (WORK), `1975` (DATE), `George MacDonald Fraser` (PERSON), `Malcolm McDowell` (PERSON), `Oliver Reed` (PERSON), `Otto von Bismarck` (LOCATION), `Alan Bates` (PERSON), `Rudi von Sternberg` (LOCATION), `Florinda Bolkan` (PERSON), `Lola Montez` (LOCATION), `Richard Lester` (PERSON)

**Relations:**

- [ ] `Royal Flash` --RELEASED_IN--> `1975`
- [ ] `Malcolm McDowell` --ACTED_IN--> `Royal Flash`
- [ ] `Oliver Reed` --ACTED_IN--> `Royal Flash`
- [ ] `Alan Bates` --ACTED_IN--> `Royal Flash`
- [ ] `Florinda Bolkan` --ACTED_IN--> `Royal Flash`
- [ ] `George MacDonald Fraser` --CREATED--> `Royal Flash`

**Dropped by domain/range:**

- ~~`Royal Flash` --BASED_ON--> `George MacDonald Fraser's second Flashman novel, "Royal Flash"`~~ (target not in entity list)
- ~~`Richard Lester` --DIRECTED_BY--> `Royal Flash`~~ (source is PERSON, expected WORK)

## 2. Otto von Bismarck

> Otto Eduard Leopold, Prince of Bismarck, Duke of Lauenburg (1 April 1815 – 30 July 1898), known as Otto von Bismarck (] ), was a conservative Prussian statesman who dominated German and European affairs from the 1860s until 1890. In the 1860s, he engineered a series of wars that unified the German states, deliberately excluding Austria, into a powerful German Empire under Prussian leadership. With that accomplished by 1871, he skillfully used balance of power diplomacy to maintain Germany's position in a Europe which, despite many disputes and war scares, remained at peace. For historian Eric Hobsbawm, it was Bismarck who "remained undisputed world champion at the game of multilateral diplom

**Entities:** `Otto Eduard Leopold, Prince of Bismarck, Duke of Lauenburg` (PERSON), `Otto von Bismarck` (PERSON), `1 April 1815` (DATE), `30 July 1898` (DATE), `German Empire` (ORGANIZATION), `Prussia` (LOCATION), `Austria` (LOCATION), `Alsace-Lorraine` (LOCATION), `France` (LOCATION), `First World War` (EVENT), `Eric Hobsbawm` (PERSON)

**Relations:**

- [ ] `Otto Eduard Leopold, Prince of Bismarck, Duke of Lauenburg` --BORN_ON--> `1 April 1815`
- [ ] `Otto Eduard Leopold, Prince of Bismarck, Duke of Lauenburg` --DIED_ON--> `30 July 1898`
- [ ] `Otto Eduard Leopold, Prince of Bismarck, Duke of Lauenburg` --NATIONALITY--> `Prussia`
- [ ] `German Empire` --LOCATED_IN--> `Prussia`
- [ ] `Alsace-Lorraine` --LOCATED_IN--> `France`

**Dropped by domain/range:**

- ~~`First World War` --PART_OF--> `EVENT`~~ (target not in entity list)
- ~~`Eric Hobsbawm` --AFFILIATED_WITH--> `ORGANIZATION`~~ (target not in entity list)
- ~~`First World War` --PART_OF--> `EVENT`~~ (target not in entity list)

## 3. Pacific Mozart Ensemble

> Pacific Edge Voices (formerly The Pacific Mozart Ensemble (PME)) is a volunteer choral organization based in Berkeley, CA. The group was formed to provide a chorus of professional quality for highly skilled and experienced singers who did not wish to make singing a full-time profession. It was to be large enough to perform the major concert literature, but small enough to remain highly selective. PEV presents a wide range of choral musical styles, including, but not limited to, traditional choral literature, new works by contemporary composers and a cappella jazz and pop. PEV performs at least three self-produced concerts sets each year, along with various collaborations, often with prominen

**Entities:** `Pacific Edge Voices` (ORGANIZATION), `The Pacific Mozart Ensemble (PME)` (ORGANIZATION), `Berkeley, CA` (LOCATION), `San Francisco Bay Area` (LOCATION), `Dave Brubeck` (PERSON), `Meredith Monk` (PERSON), `Kent Nagano` (PERSON), `Sufjan Stevens` (PERSON), `Kurt Weill` (PERSON), `Philip Glass` (PERSON), `David L` (PERSON), `2002` (DATE)

**Relations:**

- [ ] `Pacific Edge Voices` --LOCATED_IN--> `Berkeley, CA`
- [ ] `Pacific Edge Voices` --LOCATED_IN--> `San Francisco Bay Area`
- [ ] `Pacific Edge Voices` --PART_OF--> `San Francisco Bay Area`
- [ ] `Dave Brubeck` --MEMBER_OF--> `Pacific Edge Voices`
- [ ] `Meredith Monk` --MEMBER_OF--> `Pacific Edge Voices`
- [ ] `Kent Nagano` --MEMBER_OF--> `Pacific Edge Voices`
- [ ] `Sufjan Stevens` --MEMBER_OF--> `Pacific Edge Voices`

**Dropped by domain/range:**

- ~~`Pacific Edge Voices` --CREATED--> `Pacific Edge Voices`~~ (self-loop)
- ~~`The Pacific Mozart Ensemble (PME)` --CREATED--> `Pacific Edge Voices`~~ (target is ORGANIZATION, expected WORK)
- ~~`Pacific Edge Voices` --FOUNDED_BY--> `The Pacific Mozart Ensemble (PME)`~~ (target is ORGANIZATION, expected PERSON)
- ~~`Kurt Weill` --BASED_ON--> `Pacific Edge Voices`~~ (source is PERSON, expected WORK)
- ~~`Philip Glass` --BASED_ON--> `Pacific Edge Voices`~~ (source is PERSON, expected WORK)
- ~~`David L` --BASED_ON--> `Pacific Edge Voices`~~ (source is PERSON, expected WORK)
- ~~`Pacific Edge Voices` --RELEASED_IN--> `2002`~~ (source is ORGANIZATION, expected EVENT/WORK)

## 4. Kurt Weill

> Kurt Julian Weill (March 2, 1900April 3, 1950) was a German composer, active from the 1920s in his native country, and in his later years in the United States. He was a leading composer for the stage who was best known for his fruitful collaborations with Bertolt Brecht. With Brecht, he developed productions such as his best-known work "The Threepenny Opera", which included the ballad "Mack the Knife". Weill held the ideal of writing music that served a socially useful purpose. He also wrote several works for the concert hall. He became a United States citizen on August 27, 1943.

**EXTRACTION FAILED** after 3 attempts: `OutputParserException: Failed to parse Extraction from completion {"entities": [{"name": "Kurt Julian Weill", "type": "PERSON"}, {"name": "March 2, 1900", "type": "DATE"}, {"name": "April 3, 1950", "t`

## 5. Believe (Jai McDowall album)

> Believe is the debut studio album by Scottish singer and "Britain's Got Talent" winner Jai McDowall. The album was released on 9 December 2011 via Sony Music and Syco Music. A promotional single, "With or Without You" was released and performed on various UK shows such as "Daybreak".

**Entities:** `Believe` (WORK), `Jai McDowall` (PERSON), `Scotland` (LOCATION), `9 December 2011` (DATE), `Sony Music` (ORGANIZATION), `Syco Music` (ORGANIZATION), `With or Without You` (WORK), `Daybreak` (EVENT)

**Relations:**

- [ ] `Believe` --DIRECTED_BY--> `Jai McDowall`
- [ ] `Believe` --RELEASED_IN--> `9 December 2011`
- [ ] `Sony Music` --MEMBER_OF--> `Syco Music`
- [ ] `With or Without You` --PART_OF--> `Believe`
- [ ] `With or Without You` --RELEASED_IN--> `9 December 2011`
- [ ] `Jai McDowall` --NATIONALITY--> `Scotland`

**Dropped by domain/range:**

- ~~`Believe` --CREATED--> `Jai McDowall`~~ (source is WORK, expected ORGANIZATION/PERSON)
- ~~`Daybreak` --LOCATED_IN--> `UK`~~ (target not in entity list)

## 6. With or Without You

> "With or Without You" is a song by Irish rock band U2. It is the third track from their fifth studio album, "The Joshua Tree" (1987), and was released as the album's lead single on 16 March 1987. The song was the group's most successful single at the time, becoming their first number-one hit in both the United States and Canada by topping the "Billboard" Hot 100 for three weeks and the "RPM" national singles chart for one week, with a further three weeks at number two.

**Entities:** `With or Without You` (WORK), `U2` (ORGANIZATION), `The Joshua Tree` (WORK), `1987` (DATE), `16 March 1987` (DATE), `United States` (LOCATION), `Canada` (LOCATION), `Billboard` (ORGANIZATION), `Hot 100` (EVENT), `RPM` (ORGANIZATION), `national singles chart` (EVENT)

**Relations:**

- [ ] `The Joshua Tree` --RELEASED_IN--> `1987`
- [ ] `With or Without You` --RELEASED_IN--> `16 March 1987`
- [ ] `Hot 100` --LOCATED_IN--> `United States`
- [ ] `Hot 100` --LOCATED_IN--> `Canada`
- [ ] `national singles chart` --LOCATED_IN--> `Canada`
- [ ] `With or Without You` --PART_OF--> `The Joshua Tree`
- [ ] `With or Without You` --PART_OF--> `The Joshua Tree`
- [ ] `With or Without You` --PART_OF--> `The Joshua Tree`

**Dropped by domain/range:**

- ~~`With or Without You` --CREATED--> `U2`~~ (source is WORK, expected ORGANIZATION/PERSON)
- ~~`The Joshua Tree` --PART_OF--> `The Joshua Tree`~~ (self-loop)

## 7. Lake Louisvilla, Louisville

> Lake Louisvilla is a neighborhood partially located in Louisville, Kentucky. It is located between Westport Road in Louisville and KY 22 in Oldham County. Lake Louisvilla was developed in the 1920s as a summer resort for people living in the city of Louisville. The state of Kentucky drained the lake in the late 1980s due to safety concerns regarding the stability of a dam.

**Entities:** `Lake Louisvilla` (LOCATION), `Louisville` (LOCATION), `Kentucky` (LOCATION), `Westport Road` (LOCATION), `KY 22` (LOCATION), `Oldham County` (LOCATION), `1920s` (DATE), `late 1980s` (DATE), `state of Kentucky` (ORGANIZATION)

**Relations:**

- [ ] `Lake Louisvilla` --LOCATED_IN--> `Louisville`
- [ ] `Lake Louisvilla` --LOCATED_IN--> `Kentucky`
- [ ] `Lake Louisvilla` --LOCATED_IN--> `Westport Road`
- [ ] `Lake Louisvilla` --LOCATED_IN--> `KY 22`
- [ ] `Lake Louisvilla` --LOCATED_IN--> `Oldham County`
- [ ] `state of Kentucky` --LOCATED_IN--> `Kentucky`
- [ ] `Lake Louisvilla` --PART_OF--> `Louisville`
- [ ] `Lake Louisvilla` --PART_OF--> `Kentucky`
- [ ] `state of Kentucky` --PART_OF--> `Kentucky`

**Dropped by domain/range:**

- ~~`Lake Louisvilla` --CREATED--> `state of Kentucky`~~ (source is LOCATION, expected ORGANIZATION/PERSON)
- ~~`Lake Louisvilla` --RELEASED_IN--> `1920s`~~ (source is LOCATION, expected EVENT/WORK)
- ~~`state of Kentucky` --RELEASED_IN--> `late 1980s`~~ (source is ORGANIZATION, expected EVENT/WORK)

## 8. Oldham County, Kentucky

> Oldham County is a county located in the commonwealth of Kentucky. As of the 2010 census, the population was 60,316. Its county seat is La Grange. The county is named for Colonel William Oldham. Oldham County was a prohibition or completely dry county until January 2005 as the result of a 2004 'moist' vote, permitting sales of alcohol in restaurants that seat at least 100 patrons in which 70%+ of total revenue is derived from sales of food. After a vote in late 2015; Oldham county has become a completely wet county.

**Entities:** `Oldham County` (LOCATION), `Kentucky` (LOCATION), `2010 census` (EVENT), `La Grange` (LOCATION), `Colonel William Oldham` (PERSON), `January 2005` (DATE), `2004 'moist' vote` (EVENT), `late 2015` (DATE), `Oldham county` (LOCATION)

**Relations:**

- [ ] `Oldham County` --LOCATED_IN--> `Kentucky`
- [ ] `2004 'moist' vote` --PART_OF--> `Oldham County`
- [ ] `Oldham County` --PART_OF--> `2004 'moist' vote`
- [ ] `Oldham County` --LOCATED_IN--> `Kentucky`
- [ ] `Oldham County` --LOCATED_IN--> `Kentucky`

**Dropped by domain/range:**

- ~~`Oldham County` --PART_OF--> `late 2015`~~ (target is DATE, expected EVENT/LOCATION/ORGANIZATION/WORK)
- ~~`2004 'moist' vote` --PART_OF--> `late 2015`~~ (target is DATE, expected EVENT/LOCATION/ORGANIZATION/WORK)

## 9. Para Hills West, South Australia

> Para Hills West is a suburb of Adelaide, South Australia, and is within the City of Salisbury. It is on the eastern side of Main North Road, opposite Parafield Airport. The other boundaries are McIntyre Road, Bridge Road and Maxwell Road.

**Entities:** `Para Hills West` (LOCATION), `Adelaide` (LOCATION), `South Australia` (LOCATION), `City of Salisbury` (LOCATION), `Main North Road` (LOCATION), `Parafield Airport` (LOCATION), `McIntyre Road` (LOCATION), `Bridge Road` (LOCATION), `Maxwell Road` (LOCATION)

**Relations:**

- [ ] `Para Hills West` --LOCATED_IN--> `Adelaide`
- [ ] `Para Hills West` --LOCATED_IN--> `South Australia`
- [ ] `Para Hills West` --LOCATED_IN--> `City of Salisbury`
- [ ] `Para Hills West` --LOCATED_IN--> `Main North Road`
- [ ] `Para Hills West` --LOCATED_IN--> `McIntyre Road`
- [ ] `Para Hills West` --LOCATED_IN--> `Bridge Road`
- [ ] `Para Hills West` --LOCATED_IN--> `Maxwell Road`

**Dropped by domain/range:**

- ~~`Para ` --LOCATED_IN--> `Parafield Airport`~~ (source not in entity list)

## 10. City of Salisbury

> The City of Salisbury is a local government area (LGA) located on the northern fringes of Adelaide, South Australia. It has an estimated population of 138,535 people and encompasses an area of 158 km². The council's main offices are situated in the Salisbury central business district. Geographically, the region is located on the outskirts of Adelaide. In recent years the council has become a leader in water management and the use of recycled water.

**Entities:** `The City of Salisbury` (ORGANIZATION), `Adelaide` (LOCATION), `South Australia` (LOCATION), `Salisbury central business district` (LOCATION)

**Relations:**

- [ ] `The City of Salisbury` --LOCATED_IN--> `Adelaide`
- [ ] `Adelaide` --LOCATED_IN--> `South Australia`
- [ ] `The City of Salisbury` --LOCATED_IN--> `Salisbury central business district`

## 11. Blackadder's Christmas Carol

> Blackadder's Christmas Carol is a one-off episode of "Blackadder", a parody of Charles Dickens' "A Christmas Carol". It is set between "Blackadder the Third" (1987) and "Blackadder Goes Forth" (1989), and is narrated by Hugh Laurie. Produced by the BBC, it was first broadcast on BBC1 on 23 December 1988.

**Entities:** `Blackadder's Christmas Carol` (WORK), `Blackadder` (WORK), `Charles Dickens` (PERSON), `A Christmas Carol` (WORK), `Blackadder the Third` (WORK), `1987` (DATE), `Blackadder Goes Forth` (WORK), `1989` (DATE), `Hugh Laurie` (PERSON), `BBC` (ORGANIZATION), `BBC1` (ORGANIZATION), `23 December 1988` (DATE)

**Relations:**

- [ ] `Blackadder's Christmas Carol` --BASED_ON--> `A Christmas Carol`
- [ ] `Blackadder's Christmas Carol` --BASED_ON--> `Blackadder`
- [ ] `Blackadder the Third` --PART_OF--> `Blackadder`
- [ ] `Blackadder Goes Forth` --PART_OF--> `Blackadder`
- [ ] `Blackadder's Christmas Carol` --RELEASED_IN--> `23 December 1988`
- [ ] `BBC` --MEMBER_OF--> `BBC1`
- [ ] `Blackadder the Third` --RELEASED_IN--> `1987`
- [ ] `Blackadder Goes Forth` --RELEASED_IN--> `1989`

**Dropped by domain/range:**

- ~~`Blackadder's Christmas Carol` --ACTED_IN--> `Hugh Laurie`~~ (source is WORK, expected PERSON)
- ~~`Blackadder's Christmas Carol` --CREATED--> `BBC`~~ (source is WORK, expected ORGANIZATION/PERSON)

## 12. Hugh Laurie

> James Hugh Calum Laurie, {'1': ", '2': ", '3': ", '4': "} ( ; born 11 June 1959) is an English actor, director, musician, singer, comedian, and author. He became known as one half of the Fry and Laurie double act with his friend and comedy partner Stephen Fry, whom he joined in the cast of "A Bit of Fry & Laurie", "Blackadder", and "Jeeves and Wooster" in the 1980s and 1990s.

**Entities:** `James Hugh Calum Laurie` (PERSON), `Stephen Fry` (PERSON), `Fry and Laurie` (WORK), `A Bit of Fry & Laurie` (WORK), `Blackadder` (WORK), `Jeeves and Wooster` (WORK), `11 June 1959` (DATE)

**Relations:**

- [ ] `James Hugh Calum Laurie` --BORN_ON--> `11 June 1959`
- [ ] `James Hugh Calum Laurie` --ACTED_IN--> `A Bit of Fry & Laurie`
- [ ] `James Hugh Calum Laurie` --ACTED_IN--> `Blackadder`
- [ ] `James Hugh Calum Laurie` --ACTED_IN--> `Jeeves and Wooster`
- [ ] `James Hugh Calum Laurie` --SPOUSE_OF--> `Stephen Fry`
- [ ] `Fry and Laurie` --PART_OF--> `A Bit of Fry & Laurie`
- [ ] `Fry and Laurie` --PART_OF--> `Blackadder`
- [ ] `Fry and Laurie` --PART_OF--> `Jeeves and Wooster`

## 13. Thomas Fitch (politician)

> Thomas Fitch (January 27, 1838 – November 12, 1923) was an American lawyer and politician. He defended President Brigham Young of The Church of Jesus Christ of Latter-day Saints and other church leaders when Young and his denomination were prosecuted for polygamy in 1871 and 1872. He also successfully defended Virgil, Morgan, and Wyatt Earp along with Doc Holliday when they were accused of murdering Billy Clanton, and Tom and Frank McLaury during the October 25, 1881 Gunfight at the O.K. Corral.

**Entities:** `Thomas Fitch` (PERSON), `January 27, 1838` (DATE), `November 12, 1923` (DATE), `American` (LOCATION), `President Brigham Young` (PERSON), `The Church of Jesus Christ of Latter-day Saints` (ORGANIZATION), `polygamy` (EVENT), `1871` (DATE), `1872` (DATE), `Virgil` (PERSON), `Morgan` (PERSON), `Wyatt Earp` (PERSON), `Doc Holliday` (PERSON), `Billy Clanton` (PERSON), `Tom and Frank McLaury` (PERSON), `October 25, 1881` (DATE), `Gunfight at the O.K. Corral` (EVENT)

**Relations:**

- [ ] `Thomas Fitch` --BORN_ON--> `January 27, 1838`
- [ ] `Thomas Fitch` --DIED_ON--> `November 12, 1923`
- [ ] `Thomas Fitch` --NATIONALITY--> `American`
- [ ] `Gunfight at the O.K. Corral` --RELEASED_IN--> `October 25, 1881`
- [ ] `polygamy` --PART_OF--> `Gunfight at the O.K. Corral`

**Dropped by domain/range:**

- ~~`Thomas Fitch` --ACTED_IN--> `polygamy`~~ (target is EVENT, expected WORK)
- ~~`Thomas Fitch` --ACTED_IN--> `1871`~~ (target is DATE, expected WORK)
- ~~`Thomas Fitch` --ACTED_IN--> `1872`~~ (target is DATE, expected WORK)
- ~~`Thomas Fitch` --ACTED_IN--> `Virgil`~~ (target is PERSON, expected WORK)
- ~~`Thomas Fitch` --ACTED_IN--> `Morgan`~~ (target is PERSON, expected WORK)
- ~~`Thomas Fitch` --ACTED_IN--> `Wyatt Earp`~~ (target is PERSON, expected WORK)
- ~~`Thomas Fitch` --ACTED_IN--> `Doc Holliday`~~ (target is PERSON, expected WORK)
- ~~`Thomas Fitch` --ACTED_IN--> `Billy Clanton`~~ (target is PERSON, expected WORK)
- ~~`Thomas Fitch` --ACTED_IN--> `Tom and Frank McLaury`~~ (target is PERSON, expected WORK)

## 14. Doc Holliday

> John Henry "Doc" Holliday (August 14, 1851 – November 8, 1887) was an American gambler, gunfighter, and dentist, and a good friend of Wyatt Earp. He is best known for his role as a temporary deputy marshal in the events leading up to and following the Gunfight at the O.K. Corral.

**Entities:** `John Henry "Doc" Holliday` (PERSON), `August 14, 1851` (DATE), `November 8, 1887` (DATE), `Wyatt Earp` (PERSON), `Gunfight at the O.K. Corral` (EVENT)

**Relations:**

- [ ] `John Henry "Doc" Holliday` --BORN_ON--> `August 14, 1851`
- [ ] `John Henry "Doc" Holliday` --DIED_ON--> `November 8, 1887`
- [ ] `John Henry "Doc" Holliday` --SPOUSE_OF--> `Wyatt Earp`

**Dropped by domain/range:**

- ~~`Gunfight at the O.K. Corral` --LOCATED_IN--> `O.K. Corral`~~ (target not in entity list)
- ~~`John Henry "Doc" Holliday` --ACTED_IN--> `Gunfight at the O.K. Corral`~~ (target is EVENT, expected WORK)

## 15. Vaisakhi List

> Vaisakhi List (Punjabi: ਵਿਸਾਖੀ ਲਿਸਟ ) is a 2016 Punjabi film directed by Smeep Kang and starring Jimmy Shergill, Shruti Sodhi and Sunil Grover as the main cast and the film was released on 22 April 2016.

**Entities:** `Vaisakhi List` (WORK), `2016` (DATE), `22 April 2016` (DATE), `Smeep Kang` (PERSON), `Jimmy Shergill` (PERSON), `Shruti Sodhi` (PERSON), `Sunil Grover` (PERSON)

**Relations:**

- [ ] `Vaisakhi List` --DIRECTED_BY--> `Smeep Kang`
- [ ] `Vaisakhi List` --RELEASED_IN--> `22 April 2016`

## 16. Sunil Grover

> Sunil Grover (born 3 August 1977) is an Indian actor and stand-up comedian He has acted in many comedy shows but gained popularity on the Comedy nights with Kapil Show, for his portrayal of a character called Gutthi. Other popular characters portrayed by him have been Dr. Mashoor Gulati and Rinku bhabhi on The Kapil Sharma Show

**Entities:** `Sunil Grover` (PERSON), `3 August 1977` (DATE), `India` (LOCATION), `Comedy nights with Kapil Show` (WORK), `The Kapil Sharma Show` (WORK), `Gutthi` (WORK), `Dr. Mashoor Gulati` (WORK), `Rinku bhabhi` (WORK)

**Relations:**

- [ ] `Sunil Grover` --BORN_ON--> `3 August 1977`
- [ ] `Sunil Grover` --NATIONALITY--> `India`
- [ ] `Comedy nights with Kapil Show` --PART_OF--> `The Kapil Sharma Show`

**Dropped by domain/range:**

- ~~`Gutthi` --ACTED_IN--> `Sunil Grover`~~ (source is WORK, expected PERSON)
- ~~`Dr. Mashoor Gulati` --ACTED_IN--> `Sunil Grover`~~ (source is WORK, expected PERSON)
- ~~`Rinku bhabhi` --ACTED_IN--> `Sunil Grover`~~ (source is WORK, expected PERSON)

## 17. Twisted Fortune

> Twisted Fortune is a black comedy about a bumbling small-time crook (played by Charlie Murphy) who finds a bottle cap worth $1,000,000 while robbing a convenience store. The comedy also features Ike Barinholtz and Jordan Peele (both of "Mad TV"), supermodel Carol Alt, comedians Donnell Rawlings and Dave Attell, and actress Davida Williams. It was directed by comedian Victor Varnado ("End of Days"), who also acted in the movie. The screenplay was written by Jim Yoakum (who worked with Monty Python's Graham Chapman), and by Paul Sapiano. It was released in 2007 and is listed as having been filmed in New York City in the same year. It was distributed by Warner Bros.

**Entities:** `Twisted Fortune` (WORK), `Charlie Murphy` (PERSON), `Ike Barinholtz` (PERSON), `Jordan Peele` (PERSON), `Mad TV` (EVENT), `Carol Alt` (PERSON), `Donnell Rawlings` (PERSON), `Dave Attell` (PERSON), `Davida Williams` (PERSON), `Victor Varnado` (PERSON), `End of Days` (WORK), `Jim Yoakum` (PERSON), `Monty Python` (ORGANIZATION), `Graham Chapman` (PERSON), `Paul Sapiano` (PERSON), `2007` (DATE), `New York City` (LOCATION), `Warner Bros.` (ORGANIZATION)

**Relations:**

- [ ] `Twisted Fortune` --DIRECTED_BY--> `Victor Varnado`
- [ ] `Victor Varnado` --ACTED_IN--> `Twisted Fortune`
- [ ] `Twisted Fortune` --BASED_ON--> `End of Days`
- [ ] `Twisted Fortune` --RELEASED_IN--> `2007`
- [ ] `Jim Yoakum` --CREATED--> `Twisted Fortune`
- [ ] `Paul Sapiano` --CREATED--> `Twisted Fortune`

**Dropped by domain/range:**

- ~~`Twisted Fortune` --ACTED_IN--> `Charlie Murphy`~~ (source is WORK, expected PERSON)
- ~~`Twisted Fortune` --ACTED_IN--> `Ike Barinholtz`~~ (source is WORK, expected PERSON)
- ~~`Twisted Fortune` --ACTED_IN--> `Jordan Peele`~~ (source is WORK, expected PERSON)
- ~~`Twisted Fortune` --ACTED_IN--> `Carol Alt`~~ (source is WORK, expected PERSON)
- ~~`Twisted Fortune` --ACTED_IN--> `Donnell Rawlings`~~ (source is WORK, expected PERSON)
- ~~`Twisted Fortune` --ACTED_IN--> `Dave Attell`~~ (source is WORK, expected PERSON)
- ~~`Twisted Fortune` --ACTED_IN--> `Davida Williams`~~ (source is WORK, expected PERSON)
- ~~`Twisted Fortune` --LOCATED_IN--> `New York City`~~ (source is WORK, expected EVENT/LOCATION/ORGANIZATION)
- ~~`Monty Python` --MEMBER_OF--> `Graham Chapman`~~ (target is PERSON, expected ORGANIZATION)
- ~~`Warner Bros.` --DIED_IN--> `Twisted Fortune`~~ (source is ORGANIZATION, expected PERSON)
- ~~`Mad TV` --MEMBER_OF--> `Jordan Peele`~~ (source is EVENT, expected ORGANIZATION/PERSON)
- ~~`Mad TV` --MEMBER_OF--> `Ike Barinholtz`~~ (source is EVENT, expected ORGANIZATION/PERSON)

## 18. Charlie Murphy

> Charles Quinton Murphy (July 12, 1959 – April 12, 2017) was an American actor, comedian, and writer. Murphy was best known as a writer and cast member of the Comedy Central sketch-comedy series "Chappelle's Show". He was the older brother of comedian Eddie Murphy.

**Entities:** `Charles Quinton Murphy` (PERSON), `July 12, 1959` (DATE), `April 12, 2017` (DATE), `America` (LOCATION), `Comedy Central` (ORGANIZATION), `Chappelle's Show` (WORK), `Eddie Murphy` (PERSON)

**Relations:**

- [ ] `Charles Quinton Murphy` --BORN_ON--> `July 12, 1959`
- [ ] `Charles Quinton Murphy` --DIED_ON--> `April 12, 2017`
- [ ] `Charles Quinton Murphy` --NATIONALITY--> `America`
- [ ] `Charles Quinton Murphy` --ACTED_IN--> `Chappelle's Show`
- [ ] `Charles Quinton Murphy` --SPOUSE_OF--> `Eddie Murphy`

**Dropped by domain/range:**

- ~~`Chappelle's Show` --CREATED--> `Comedy Central`~~ (source is WORK, expected ORGANIZATION/PERSON)

## 19. Bill Dudman

> Dudman was educated at King's College, Taunton; the University of Hull and Lincoln Theological College. After three years in the Royal Navy he was ordained Deacon in 1952; and Priest in 1953. After curacies at Shiregreen,Wombwell and Frodingham he was Industrial Chaplain to the Bishop of Lincoln from 1957 to 1971. He was Fourth Canon Residentiary of Lincoln Cathedral from 1971; and its Treasurer from 1975.

**Entities:** `Dudman` (PERSON), `King's College, Taunton` (LOCATION), `University of Hull` (LOCATION), `Lincoln Theological College` (LOCATION), `Royal Navy` (ORGANIZATION), `Deacon` (WORK), `Priest` (WORK), `Shiregreen` (LOCATION), `Wombwell` (LOCATION), `Frodingham` (LOCATION), `Bishop of Lincoln` (PERSON), `Industrial Chaplain` (WORK), `Lincoln Cathedral` (LOCATION), `Fourth Canon Residentiary` (WORK), `Treasurer` (WORK), `1952` (DATE), `1953` (DATE), `1957` (DATE), `1971` (DATE), `1975` (DATE)

**Relations:**

- [ ] `Dudman` --MEMBER_OF--> `Royal Navy`
- [ ] `Dudman` --CREATED--> `Deacon`
- [ ] `Dudman` --CREATED--> `Priest`
- [ ] `Dudman` --CREATED--> `Industrial Chaplain`
- [ ] `Dudman` --CREATED--> `Fourth Canon Residentiary`
- [ ] `Dudman` --CREATED--> `Treasurer`

**Dropped by domain/range:**

- ~~`Deacon` --PART_OF--> `1952`~~ (target is DATE, expected EVENT/LOCATION/ORGANIZATION/WORK)
- ~~`Priest` --PART_OF--> `1953`~~ (target is DATE, expected EVENT/LOCATION/ORGANIZATION/WORK)
- ~~`Industrial Chaplain` --PART_OF--> `1957`~~ (target is DATE, expected EVENT/LOCATION/ORGANIZATION/WORK)
- ~~`Industrial Chaplain` --PART_OF--> `1971`~~ (target is DATE, expected EVENT/LOCATION/ORGANIZATION/WORK)
- ~~`Fourth Canon Residentiary` --PART_OF--> `1971`~~ (target is DATE, expected EVENT/LOCATION/ORGANIZATION/WORK)
- ~~`Treasurer` --PART_OF--> `1975`~~ (target is DATE, expected EVENT/LOCATION/ORGANIZATION/WORK)

## 20. Frodingham, Lincolnshire

> Frodingham was a hamlet in Lincolnshire which has grown into a suburb of Scunthorpe, North Lincolnshire. Although the village lay directly to the south of what is now Scunthorpe town centre, the name Frodingham is now often used to refer to the area directly to the north of the town centre.

**Entities:** `Frodingham` (LOCATION), `Lincolnshire` (LOCATION), `Scunthorpe` (LOCATION), `North Lincolnshire` (LOCATION)

**Relations:**

- [ ] `Frodingham` --LOCATED_IN--> `Lincolnshire`
- [ ] `Scunthorpe` --LOCATED_IN--> `North Lincolnshire`
- [ ] `Frodingham` --LOCATED_IN--> `Lincolnshire`
- [ ] `Frodingham` --LOCATED_IN--> `Scunthorpe`
- [ ] `Frodingham` --LOCATED_IN--> `Scunthorpe`

**Dropped by domain/range:**

- ~~`Scunth, town centre` --LOCATED_IN--> `Scunthorpe`~~ (source not in entity list)

## 21. The Hungry Hustlerz: Starvation Is Motivation

> The Hungry Hustlerz: Starvation Is Motivation is the fifth studio album by Afroman.

**Entities:** `The Hungry Hustlerz: Starvation Is Motivation` (WORK), `Afroman` (PERSON)

**Relations:**

- [ ] `Afroman` --CREATED--> `The Hungry Hustlerz: Starvation Is Motivation`

**Dropped by domain/range:**

- ~~`The Hungry Hustlerz: Starvation Is Motivation` --BASED_ON--> `The Hungry Hustlerz: Starvation Is Motivation`~~ (self-loop)

## 22. Afroman

> Joseph Edgar Foreman (born July 28, 1974), better known by his stage name Afroman, is an American rapper and musician. He is best known for the hit single "Because I Got High". He was nominated for a Grammy award in 2002.

**Entities:** `Joseph Edgar Foreman` (PERSON), `Afroman` (PERSON), `July 28, 1974` (DATE), `United States` (LOCATION), `Because I Got High` (WORK), `Grammy` (ORGANIZATION), `2002` (DATE)

**Relations:**

- [ ] `Joseph Edgar Foreman` --BORN_ON--> `July 28, 1974`
- [ ] `Joseph Edgar Foreman` --NATIONALITY--> `United States`
- [ ] `Because I Got High` --RELEASED_IN--> `2002`
- [ ] `Joseph Edgar Foreman` --ACTED_IN--> `Because I Got High`
- [ ] `Joseph Edgar Foreman` --MEMBER_OF--> `Grammy`

**Dropped by domain/range:**

- ~~`Grammy` --NATIONALITY--> `United States`~~ (source is ORGANIZATION, expected PERSON)

## 23. Twelfth United States Army Group

> The Twelfth United States Army Group was the largest and most powerful United States Army formation ever to take to the field. It controlled the majority of American forces on the Western Front in 1944 and 1945. It was commanded by General Omar Bradley with its headquarters established in London on 14 July 1944.

**Entities:** `The Twelfth United States Army Group` (ORGANIZATION), `United States Army` (ORGANIZATION), `Western Front` (LOCATION), `1944` (DATE), `1945` (DATE), `General Omar Bradley` (PERSON), `London` (LOCATION), `14 July 1944` (DATE)

**Relations:**

- [ ] `The Twelfth United States Army Group` --LOCATED_IN--> `Western Front`
- [ ] `The Twelfth United States Army Group` --LOCATED_IN--> `London`
- [ ] `The Twelfth United States Army Group` --PART_OF--> `United States Army`
- [ ] `The Twelfth United States Army Group` --FOUNDED_BY--> `General Omar Bradley`

**Dropped by domain/range:**

- ~~`The Twelfth United States Army Group` --CREATED--> `United States Army`~~ (target is ORGANIZATION, expected WORK)
- ~~`The Twelfth United States Army Group` --LOCATED_IN--> `1944`~~ (target is DATE, expected LOCATION)
- ~~`The Twelfth United States Army Group` --LOCATED_IN--> `14 July 1944`~~ (target is DATE, expected LOCATION)

## 24. Omar Bradley

> General of the Army Omar Nelson Bradley (February 12, 1893 – April 8, 1981), nicknamed "Brad", was a highly distinguished senior officer of the United States Army during and after World War II. Bradley was the first Chairman of the Joint Chiefs of Staff and oversaw the U.S. military's policy-making in the Korean War.

**Entities:** `General of the Army Omar Nelson Bradley` (PERSON), `Brad` (PERSON), `United States Army` (ORGANIZATION), `World War II` (EVENT), `Korean War` (EVENT), `February 12, 1893` (DATE), `April 8, 1981` (DATE), `Chairman of the Joint Chiefs of Staff` (WORK)

**Relations:**

- [ ] `General of the Army Omar Nelson Bradley` --BORN_ON--> `February 12, 1893`
- [ ] `General of the Army Omar Nelson Bradley` --DIED_ON--> `April 8, 1981`
- [ ] `General of the Army Omar Nelson Bradley` --MEMBER_OF--> `United States Army`
- [ ] `General of the Army Omar Nelson Bradley` --SPOUSE_OF--> `Brad`
- [ ] `Chairman of the Joint Chiefs of Staff` --PART_OF--> `Korean War`
- [ ] `Chairman of the Joint Chiefs of Staff` --PART_OF--> `World War II`

**Dropped by domain/range:**

- ~~`General of the Army Omar Nelson Bradley` --NATIONALITY--> `United States Army`~~ (target is ORGANIZATION, expected LOCATION)

## 25. Lyman Sherwood

> Lyman Sherwood (August 5, 1802 Hoosick, Rensselaer County, New York – September 2, 1865 Lyons, Wayne County, New York) was an American lawyer and politician from New York.

**Entities:** `Lyman Sherwood` (PERSON), `August 5, 1802` (DATE), `Hoosick, Rensselaer County, New York` (LOCATION), `September 2, 1865` (DATE), `Lyons, Wayne County, New York` (LOCATION), `New York` (LOCATION)

**Relations:**

- [ ] `Lyman Sherwood` --BORN_ON--> `August 5, 1802`
- [ ] `Lyman Sherwood` --BORN_IN--> `Hoosick, Rensselaer County, New York`
- [ ] `Lyman Sherwood` --DIED_ON--> `September 2, 1865`
- [ ] `Lyman Sherwood` --DIED_IN--> `Lyons, Wayne County, New York`
- [ ] `Hoosick, Rensselaer County, New York` --LOCATED_IN--> `New York`
- [ ] `Lyons, Wayne County, New York` --LOCATED_IN--> `New York`

## 26. Hoosick, New York

> Hoosick is a town in Rensselaer County, New York, United States. The population was 6,924 at the 2010 census. It was named from the Hoosic River.

**Entities:** `Hoosick` (LOCATION), `Rensselaer County` (LOCATION), `New York` (LOCATION), `United States` (LOCATION), `2010 census` (EVENT)

**Relations:**

- [ ] `Hoosick` --LOCATED_IN--> `Rensselaer County`
- [ ] `Rensselaer County` --LOCATED_IN--> `New York`
- [ ] `New York` --LOCATED_IN--> `United States`
- [ ] `2010 census` --PART_OF--> `Hoosick`

## 27. Robert Holding

> Robert Earl Holding (November 29, 1926 – April 19, 2013) was an American businessman who owned Sinclair Oil Corporation, the Little America Hotels, the Grand America Hotel, the Westgate Hotel in San Diego, California (directed by Georg Hochfilzer), and two ski resorts, Sun Valley in central Idaho since 1977, and Snowbasin near Ogden, Utah, since 1984.

**EXTRACTION FAILED** after 3 attempts: `OutputParserException: Failed to parse Extraction from completion {"entities": [{"name": "Robert Earl Holding", "type": "PERSON"}, {"name": "November 29, 1926", "type": "DATE"}, {"name": "April 19, 20`

## 28. Sinclair Oil Corporation

> Sinclair Oil Corporation is an American petroleum corporation, founded by Harry F. Sinclair on May 1, 1916, as the Sinclair Oil and Refining Corporation by combining the assets of 11 small petroleum companies. Originally a New York corporation, Sinclair Oil reincorporated in Wyoming in 1976. The corporation's logo features the silhouette of a large green dinosaur.

**Entities:** `Sinclair Oil Corporation` (ORGANIZATION), `Harry F. Sinclair` (PERSON), `May 1, 1916` (DATE), `Sinclair Oil and Refining Corporation` (ORGANIZATION), `New York` (LOCATION), `Wyoming` (LOCATION), `1976` (DATE)

**Relations:**

- [ ] `Sinclair Oil Corporation` --FOUNDED_BY--> `Harry F. Sinclair`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --LOCATED_IN--> `New York`
- [ ] `Sinclair Oil Corporation` --LOCATED_IN--> `Wyoming`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`
- [ ] `Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil and Refining Corporation`

**Dropped by domain/range:**

- ~~`May 1, 1916` --RELEASED_IN--> `Sinclair Oil and Refining Corporation`~~ (source is DATE, expected EVENT/WORK)
- ~~`Sinclair Oil Corporation` --PART_OF--> `Sinclair Oil`~~ (target not in entity list)

## 29. On the Radio (Regina Spektor song)

> "On the Radio" is the first single from Regina Spektor's fourth album, "Begin to Hope". The chorus contains references to the song "November Rain" by Guns N' Roses.

**Entities:** `On the Radio` (WORK), `Regina Spektor` (PERSON), `Begin to Hope` (WORK), `November Rain` (WORK), `Guns N' Roses` (ORGANIZATION)

**Relations:**

- _none kept_

**Dropped by domain/range:**

- ~~`On the Radio` --CREATED--> `Regina Spektor`~~ (source is WORK, expected ORGANIZATION/PERSON)
- ~~`Begin to Hope` --CREATED--> `Regina Spektor`~~ (source is WORK, expected ORGANIZATION/PERSON)
- ~~`November Rain` --CREATED--> `Guns N' Roses`~~ (source is WORK, expected ORGANIZATION/PERSON)

## 30. November Rain

> "November Rain" is a power ballad by the American hard rock band Guns N' Roses. Written by the band's lead singer Axl Rose, the song was released as a single in 1992 from their third studio album, "Use Your Illusion I" (1991). It features a sweeping orchestral backing and is one of Guns N' Roses' longest songs.

**Entities:** `November Rain` (WORK), `Guns N' Roses` (ORGANIZATION), `Axl Rose` (PERSON), `1992` (DATE), `Use Your Illusion I` (WORK), `1991` (DATE)

**Relations:**

- [ ] `November Rain` --RELEASED_IN--> `1992`
- [ ] `Use Your Illusion I` --RELEASED_IN--> `1991`
- [ ] `Guns N' Roses` --CREATED--> `Use Your Illusion I`
- [ ] `Guns N' Roses` --CREATED--> `November Rain`

**Dropped by domain/range:**

- ~~`November Rain` --CREATED--> `Axl Rose`~~ (source is WORK, expected ORGANIZATION/PERSON)
