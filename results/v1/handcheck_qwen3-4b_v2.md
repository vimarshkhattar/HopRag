# Extraction hand-check — qwen3:4b

Mark each relation ✅ correct / ❌ wrong / ⚠️ arguable.
Relation precision = ✅ / (✅ + ❌).

## 1. Royal Flash (film)

> Royal Flash is a 1975 film based on George MacDonald Fraser's second Flashman novel, "Royal Flash". It stars Malcolm McDowell as Flashman. Additionally, Oliver Reed appeared in the role of Otto von Bismarck, Alan Bates as Rudi von Sternberg, and Florinda Bolkan played Lola Montez. Fraser wrote the screenplay and the film was directed by Richard Lester.

**Entities:** `Royal Flash` (WORK), `1975` (DATE), `George MacDonald Fraser` (PERSON), `Flashman` (WORK), `Malcolm McDowell` (PERSON), `Flashman` (PERSON), `Oliver Reed` (PERSON), `Otto von Bismarck` (PERSON), `Alan Bates` (PERSON), `Rudi von Sternberg` (PERSON), `Florinda Bolkan` (PERSON), `Lola Montez` (PERSON), `Richard Lester` (PERSON)

**Relations:**

- [ ] `Royal Flash` --DIRECTED_BY--> `Richard Lester`
- [ ] `Malcolm McDowell` --ACTED_IN--> `Royal Flash`
- [ ] `Oliver Reed` --ACTED_IN--> `Royal Flash`
- [ ] `Oliver Reed` --ACTED_IN--> `Royal Flash`
- [ ] `Alan Bates` --ACTED_IN--> `Royal Flash`
- [ ] `Florinda Bolkan` --ACTED_IN--> `Royal Flash`
- [ ] `George MacDonald Fraser` --ACTED_IN--> `Royal Flash`
- [ ] `Royal Flash` --RELEASED_IN--> `1975`

**Dropped by domain/range:**

- ~~`Royal Flash` --BASED_ON--> `Flashman`~~ (target is PERSON, expected WORK)

## 2. Otto von Bismarck

> Otto Eduard Leopold, Prince of Bismarck, Duke of Lauenburg (1 April 1815 – 30 July 1898), known as Otto von Bismarck (] ), was a conservative Prussian statesman who dominated German and European affairs from the 1860s until 1890. In the 1860s, he engineered a series of wars that unified the German states, deliberately excluding Austria, into a powerful German Empire under Prussian leadership. With that accomplished by 1871, he skillfully used balance of power diplomacy to maintain Germany's position in a Europe which, despite many disputes and war scares, remained at peace. For historian Eric Hobsbawm, it was Bismarck who "remained undisputed world champion at the game of multilateral diplom

**Entities:** `Otto Eduard Leopold, Prince of Bismarck, Duke of Lauenburg` (PERSON), `Otto von Bismarck` (PERSON), `1 April 1815` (DATE), `30 July 1898` (DATE), `Prussian` (LOCATION), `Germany` (LOCATION), `European` (LOCATION), `Austria` (LOCATION), `Alsace-Lorraine` (LOCATION), `France` (LOCATION), `First World War` (EVENT)

**Relations:**

- [ ] `Otto Eduard Leopold, Prince of Bismarck, Duke of Lauenburg` --BORN_ON--> `1 April 1815`
- [ ] `Otto Eduard Leopold, Prince of Bismarck, Duke of Lauenburg` --DIED_ON--> `30 July 1898`
- [ ] `Otto Eduard Leopold, Prince of Bismarck, Duke of Lauenburg` --NATIONALITY--> `Prussian`
- [ ] `Otto von Bismarck` --NATIONALITY--> `Prussian`
- [ ] `Otto Eduard Leopold, Prince of Bismarck, Duke of Lauenburg` --BORN_IN--> `Prussian`
- [ ] `Otto Eduard Leopold, Prince of Bismarck, Duke of Lauenburg` --DIED_IN--> `Prussian`
- [ ] `First World War` --PART_OF--> `Germany`
- [ ] `First World War` --PART_OF--> `Austria`
- [ ] `First World War` --PART_OF--> `France`

**Dropped by domain/range:**

- ~~`First World War` --PART_OF--> `Europe`~~ (target not in entity list)

## 3. Pacific Mozart Ensemble

> Pacific Edge Voices (formerly The Pacific Mozart Ensemble (PME)) is a volunteer choral organization based in Berkeley, CA. The group was formed to provide a chorus of professional quality for highly skilled and experienced singers who did not wish to make singing a full-time profession. It was to be large enough to perform the major concert literature, but small enough to remain highly selective. PEV presents a wide range of choral musical styles, including, but not limited to, traditional choral literature, new works by contemporary composers and a cappella jazz and pop. PEV performs at least three self-produced concerts sets each year, along with various collaborations, often with prominen

**Entities:** `Pacific Edge Voices` (ORGANIZATION), `The Pacific Mozart Ensemble (PME)` (ORGANIZATION), `Berkeley` (LOCATION), `CA` (LOCATION), `Dave Brubeck` (PERSON), `Meredith Monk` (PERSON), `Kent Nagano` (PERSON), `Sufjan Stevens` (PERSON), `San Francisco Bay Area` (LOCATION)

**Relations:**

- [ ] `Pacific Edge Voices` --MEMBER_OF--> `The Pacific Mozart Ensemble (PME)`
- [ ] `Dave Brubeck` --MEMBER_OF--> `Pacific Edge Voices`
- [ ] `Meredith Monk` --MEMBER_OF--> `Pacific Edge Voices`
- [ ] `Kent Nagano` --MEMBER_OF--> `Pacific Edge Voices`
- [ ] `Sufjan Stevens` --MEMBER_OF--> `Pacific Edge Voices`

**Dropped by domain/range:**

- ~~`Pacific Edge Voices` --BASED_ON--> `The Pacific Mozart Ensemble (PME)`~~ (source is ORGANIZATION, expected WORK)
- ~~`Pacific Edge Voices` --BASED_ON--> `Berkeley`~~ (source is ORGANIZATION, expected WORK)
- ~~`Pacific Edge Voices` --BASED_ON--> `CA`~~ (source is ORGANIZATION, expected WORK)

## 4. Kurt Weill

> Kurt Julian Weill (March 2, 1900April 3, 1950) was a German composer, active from the 1920s in his native country, and in his later years in the United States. He was a leading composer for the stage who was best known for his fruitful collaborations with Bertolt Brecht. With Brecht, he developed productions such as his best-known work "The Threepenny Opera", which included the ballad "Mack the Knife". Weill held the ideal of writing music that served a socially useful purpose. He also wrote several works for the concert hall. He became a United States citizen on August 27, 1943.

**Entities:** `Kurt Julian Weill` (PERSON), `March 2, 1900` (DATE), `April 3, 1950` (DATE), `German` (LOCATION), `United States` (LOCATION), `Bertolt Brecht` (PERSON), `The Threepenny Opera` (WORK), `Mack the Knife` (WORK), `August 27, 1943` (DATE)

**Relations:**

- [ ] `Kurt Julian Weill` --BORN_ON--> `March 2, 1900`
- [ ] `Kurt Julian Weill` --DIED_ON--> `April 3, 1950`
- [ ] `Kurt Julian Weill` --NATIONALITY--> `German`
- [ ] `Kurt Julian Weill` --ACTED_IN--> `The Threepenny Opera`
- [ ] `Kurt Julian Weill` --ACTED_IN--> `Mack the Knife`
- [ ] `Bertolt Brecht` --SPOUSE_OF--> `Kurt Julian Weill`
- [ ] `Kurt Julian Weill` --CREATED--> `The Threepenny Opera`
- [ ] `Kurt Julian Weill` --CREATED--> `Mack the Knife`
- [ ] `Kurt Julian Weill` --BORN_IN--> `German`
- [ ] `Kurt Julian Weill` --DIED_IN--> `United States`
- [ ] `Kurt Julian Weill` --NATIONALITY--> `United States`
- [ ] `Kurt Julian Weill` --BORN_ON--> `August 27, 1943`
- [ ] `Kurt Julian Weill` --DIED_ON--> `August 27, 1943`

**Dropped by domain/range:**

- ~~`Kurt Julian Weill` --FOUNDED_BY--> `United States`~~ (source is PERSON, expected ORGANIZATION)

## 5. Believe (Jai McDowall album)

> Believe is the debut studio album by Scottish singer and "Britain's Got Talent" winner Jai McDowall. The album was released on 9 December 2011 via Sony Music and Syco Music. A promotional single, "With or Without You" was released and performed on various UK shows such as "Daybreak".

**Entities:** `Believe` (WORK), `Jai McDowall` (PERSON), `Scotland` (LOCATION), `Britain's Got Talent` (EVENT), `9 December 2011` (DATE), `Sony Music` (ORGANIZATION), `Syco Music` (ORGANIZATION), `With or Without You` (WORK), `Daybreak` (EVENT)

**Relations:**

- [ ] `Believe` --DIRECTED_BY--> `Jai McDowall`
- [ ] `Believe` --RELEASED_IN--> `9 December 2011`
- [ ] `Sony Music` --CREATED--> `Believe`
- [ ] `Syco Music` --CREATED--> `Believe`
- [ ] `With or Without You` --PART_OF--> `Daybreak`

## 6. With or Without You

> "With or Without You" is a song by Irish rock band U2. It is the third track from their fifth studio album, "The Joshua Tree" (1987), and was released as the album's lead single on 16 March 1987. The song was the group's most successful single at the time, becoming their first number-one hit in both the United States and Canada by topping the "Billboard" Hot 100 for three weeks and the "RPM" national singles chart for one week, with a further three weeks at number two.

**Entities:** `With or Without You` (WORK), `U2` (ORGANIZATION), `The Joshua Tree` (WORK), `1987` (DATE), `16 March 1987` (DATE), `United States` (LOCATION), `Canada` (LOCATION), `Billboard` (ORGANIZATION), `RPM` (ORGANIZATION)

**Relations:**

- [ ] `U2` --CREATED--> `The Joshua Tree`
- [ ] `The Joshua Tree` --RELEASED_IN--> `1987`
- [ ] `The Joshua Tree` --RELEASED_IN--> `16 March 1987`
- [ ] `With or Without You` --PART_OF--> `The Joshua Tree`
- [ ] `Billboard` --PART_OF--> `United States`
- [ ] `RPM` --PART_OF--> `Canada`

**Dropped by domain/range:**

- ~~`With or Without You` --ACTED_IN--> `U2`~~ (source is WORK, expected PERSON)

## 7. Lake Louisvilla, Louisville

> Lake Louisvilla is a neighborhood partially located in Louisville, Kentucky. It is located between Westport Road in Louisville and KY 22 in Oldham County. Lake Louisvilla was developed in the 1920s as a summer resort for people living in the city of Louisville. The state of Kentucky drained the lake in the late 1980s due to safety concerns regarding the stability of a dam.

**Entities:** `Lake Louisvilla` (LOCATION), `Louisville` (LOCATION), `Kentucky` (LOCATION), `Westport Road` (LOCATION), `KY 22` (LOCATION), `Oldham County` (LOCATION), `1920s` (DATE), `late 1980s` (DATE)

**Relations:**

- [ ] `Lake Louisvilla` --LOCATED_IN--> `Louisville`
- [ ] `Lake Louisvilla` --LOCATED_IN--> `Kentucky`
- [ ] `Lake Louisvilla` --LOCATED_IN--> `Oldham County`
- [ ] `Lake Louisvilla` --LOCATED_IN--> `Westport Road`
- [ ] `Lake Louisvilla` --LOCATED_IN--> `KY 22`

**Dropped by domain/range:**

- ~~`Lake Louisvilla` --PART_OF--> `1920s`~~ (target is DATE, expected EVENT/LOCATION/ORGANIZATION/WORK)
- ~~`Lake Louisvilla` --PART_OF--> `late 1980s`~~ (target is DATE, expected EVENT/LOCATION/ORGANIZATION/WORK)

## 8. Oldham County, Kentucky

> Oldham County is a county located in the commonwealth of Kentucky. As of the 2010 census, the population was 60,316. Its county seat is La Grange. The county is named for Colonel William Oldham. Oldham County was a prohibition or completely dry county until January 2005 as the result of a 2004 'moist' vote, permitting sales of alcohol in restaurants that seat at least 100 patrons in which 70%+ of total revenue is derived from sales of food. After a vote in late 2015; Oldham county has become a completely wet county.

**Entities:** `Oldham County` (LOCATION), `Kentucky` (LOCATION), `La Grange` (LOCATION), `Colonel William Oldham` (PERSON), `2010` (DATE), `January 2005` (DATE), `2004` (DATE), `2015` (DATE), `2004` (DATE)

**Relations:**

- [ ] `Oldham County` --LOCATED_IN--> `Kentucky`
- [ ] `Colonel William Oldham` --NATIONALITY--> `Oldham County`
- [ ] `Oldham County` --PART_OF--> `Kentucky`

**Dropped by domain/range:**

- ~~`Oldham County` --BORN_IN--> `La Grange`~~ (source is LOCATION, expected PERSON)
- ~~`Oldham County` --FOUNDED_BY--> `Colonel William Oldham`~~ (source is LOCATION, expected ORGANIZATION)
- ~~`Oldham County` --RELEASED_IN--> `2010`~~ (source is LOCATION, expected EVENT/WORK)
- ~~`Oldham County` --RELEASED_IN--> `January 2005`~~ (source is LOCATION, expected EVENT/WORK)
- ~~`Oldham County` --PART_OF--> `2004`~~ (target is DATE, expected EVENT/LOCATION/ORGANIZATION/WORK)
- ~~`Oldham County` --PART_OF--> `2015`~~ (target is DATE, expected EVENT/LOCATION/ORGANIZATION/WORK)

## 9. Para Hills West, South Australia

> Para Hills West is a suburb of Adelaide, South Australia, and is within the City of Salisbury. It is on the eastern side of Main North Road, opposite Parafield Airport. The other boundaries are McIntyre Road, Bridge Road and Maxwell Road.

**Entities:** 

**Relations:**

- _none kept_

## 10. City of Salisbury

> The City of Salisbury is a local government area (LGA) located on the northern fringes of Adelaide, South Australia. It has an estimated population of 138,535 people and encompasses an area of 158 km². The council's main offices are situated in the Salisbury central business district. Geographically, the region is located on the outskirts of Adelaide. In recent years the council has become a leader in water management and the use of recycled water.

**Entities:** `The City of Salisbury` (ORGANIZATION), `Adelaide` (LOCATION), `South Australia` (LOCATION), `Salisbury central business district` (LOCATION), `138,535` (DATE), `158 km²` (DATE)

**Relations:**

- [ ] `The City of Salisbury` --LOCATED_IN--> `Adelaide`
- [ ] `The City of Salisbury` --LOCATED_IN--> `South Australia`
- [ ] `The City of Salisbury` --PART_OF--> `Salisbury central business district`
- [ ] `The City of Salisbury` --PART_OF--> `Adelaide`
- [ ] `The City of Salisbury` --PART_OF--> `South Australia`

## 11. Blackadder's Christmas Carol

> Blackadder's Christmas Carol is a one-off episode of "Blackadder", a parody of Charles Dickens' "A Christmas Carol". It is set between "Blackadder the Third" (1987) and "Blackadder Goes Forth" (1989), and is narrated by Hugh Laurie. Produced by the BBC, it was first broadcast on BBC1 on 23 December 1988.

**Entities:** `Blackadder's Christmas Carol` (WORK), `Blackadder` (WORK), `Charles Dickens` (PERSON), `A Christmas Carol` (WORK), `Blackadder the Third` (WORK), `Blackadder Goes Forth` (WORK), `Hugh Laurie` (PERSON), `BBC` (ORGANIZATION), `BBC1` (ORGANIZATION), `23 December 1988` (DATE)

**Relations:**

- [ ] `Blackadder's Christmas Carol` --PART_OF--> `Blackadder`
- [ ] `Blackadder's Christmas Carol` --BASED_ON--> `A Christmas Carol`
- [ ] `Blackadder the Third` --RELEASED_IN--> `23 December 1988`
- [ ] `Blackadder Goes Forth` --RELEASED_IN--> `23 December 1988`
- [ ] `Hugh Laurie` --ACTED_IN--> `Blackadder's Christmas Carol`
- [ ] `BBC` --MEMBER_OF--> `BBC1`
- [ ] `BBC1` --MEMBER_OF--> `BBC`
- [ ] `Blackadder's Christmas Carol` --RELEASED_IN--> `23 December 1988`

_(1 relation(s) auto-reversed by domain/range repair)_


**Dropped by domain/range:**

- ~~`Blackadder's Christmas Carol` --NATIONALITY--> `23 December 1988`~~ (source is WORK, expected PERSON)

## 12. Hugh Laurie

> James Hugh Calum Laurie, {'1': ", '2': ", '3': ", '4': "} ( ; born 11 June 1959) is an English actor, director, musician, singer, comedian, and author. He became known as one half of the Fry and Laurie double act with his friend and comedy partner Stephen Fry, whom he joined in the cast of "A Bit of Fry & Laurie", "Blackadder", and "Jeeves and Wooster" in the 1980s and 1990s.

**Entities:** `James Hugh Calum Laurie` (PERSON), `11 June 1959` (DATE), `English` (LOCATION), `Stephen Fry` (PERSON), `A Bit of Fry & Laurie` (WORK), `Blackadder` (WORK), `Jeeves and Wooster` (WORK)

**Relations:**

- [ ] `James Hugh Calum Laurie` --ACTED_IN--> `A Bit of Fry & Laurie`
- [ ] `James Hugh Calum Laurie` --ACTED_IN--> `Blackadder`
- [ ] `James Hugh Calum Laurie` --ACTED_IN--> `Jeeves and Wooster`
- [ ] `James Hugh Calum Laurie` --SPOUSE_OF--> `Stephen Fry`

## 13. Thomas Fitch (politician)

> Thomas Fitch (January 27, 1838 – November 12, 1923) was an American lawyer and politician. He defended President Brigham Young of The Church of Jesus Christ of Latter-day Saints and other church leaders when Young and his denomination were prosecuted for polygamy in 1871 and 1872. He also successfully defended Virgil, Morgan, and Wyatt Earp along with Doc Holliday when they were accused of murdering Billy Clanton, and Tom and Frank McLaury during the October 25, 1881 Gunfight at the O.K. Corral.

**Entities:** `Thomas Fitch` (PERSON), `January 27, 1838` (DATE), `November 12, 1923` (DATE), `American` (LOCATION), `The Church of Jesus Christ of Latter-day Saints` (ORGANIZATION), `Brigham Young` (PERSON), `Virgil` (PERSON), `Morgan` (PERSON), `Wyatt Earp` (PERSON), `Doc Holliday` (PERSON), `Billy Clanton` (PERSON), `Tom McLaury` (PERSON), `Frank McLaury` (PERSON), `October 25, 1881` (DATE), `O.K. Corral` (LOCATION)

**Relations:**

- [ ] `Thomas Fitch` --BORN_ON--> `January 27, 1838`
- [ ] `Thomas Fitch` --DIED_ON--> `November 12, 1923`
- [ ] `Thomas Fitch` --NATIONALITY--> `American`
- [ ] `Thomas Fitch` --MEMBER_OF--> `The Church of Jesus Christ of Latter-day Saints`
- [ ] `The Church of Jesus Christ of Latter-day Saints` --LOCATED_IN--> `O.K. Corral`

_(1 relation(s) auto-reversed by domain/range repair)_


**Dropped by domain/range:**

- ~~`Brigham Young` --ACTED_IN--> `The Church of Jesus Christ of Latter-day Saints`~~ (target is ORGANIZATION, expected WORK)
- ~~`Virgil` --ACTED_IN--> `The Church of Jesus Christ of Latter-day Saints`~~ (target is ORGANIZATION, expected WORK)
- ~~`Morgan` --ACTED_IN--> `The Church of Jesus Christ of Latter-day Saints`~~ (target is ORGANIZATION, expected WORK)
- ~~`Wyatt Earp` --ACTED_IN--> `The Church of Jesus Christ of Latter-day Saints`~~ (target is ORGANIZATION, expected WORK)
- ~~`Doc Holliday` --ACTED_IN--> `The Church of Jesus Christ of Latter-day Saints`~~ (target is ORGANIZATION, expected WORK)
- ~~`Billy Clanton` --ACTED_IN--> `The Church of Jesus Christ of Latter-day Saints`~~ (target is ORGANIZATION, expected WORK)
- ~~`Tom McLaury` --ACTED_IN--> `The Church of Jesus Christ of Latter-day Saints`~~ (target is ORGANIZATION, expected WORK)
- ~~`Frank McLaury` --ACTED_IN--> `The Church of Jesus Christ of Latter-day Saints`~~ (target is ORGANIZATION, expected WORK)
- ~~`The Church of Jesus Christ of Latter-day Saints` --PART_OF--> `October 25, 1881`~~ (target is DATE, expected EVENT/LOCATION/ORGANIZATION/WORK)
- ~~`O.K. Corral` --PART_OF--> `October 25, 1881`~~ (target is DATE, expected EVENT/LOCATION/ORGANIZATION/WORK)

## 14. Doc Holliday

> John Henry "Doc" Holliday (August 14, 1851 – November 8, 1887) was an American gambler, gunfighter, and dentist, and a good friend of Wyatt Earp. He is best known for his role as a temporary deputy marshal in the events leading up to and following the Gunfight at the O.K. Corral.

**Entities:** `John Henry "Doc" Holliday` (PERSON), `August 14, 1851` (DATE), `November 8, 1887` (DATE), `Wyatt Earp` (PERSON), `Gunfight at the O.K. Corral` (EVENT), `O.K. Corral` (LOCATION)

**Relations:**

- [ ] `John Henry "Doc" Holliday` --BORN_ON--> `August 14, 1851`
- [ ] `John Henry "Doc" Holliday` --DIED_ON--> `November 8, 1887`
- [ ] `John Henry "Doc" Holliday` --SPOUSE_OF--> `Wyatt Earp`
- [ ] `Gunfight at the O.K. Corral` --PART_OF--> `O.K. Corral`

**Dropped by domain/range:**

- ~~`John Henry "Doc" Holliday` --ACTED_IN--> `Gunfight at the O.K. Corral`~~ (target is EVENT, expected WORK)

## 15. Vaisakhi List

> Vaisakhi List (Punjabi: ਵਿਸਾਖੀ ਲਿਸਟ ) is a 2016 Punjabi film directed by Smeep Kang and starring Jimmy Shergill, Shruti Sodhi and Sunil Grover as the main cast and the film was released on 22 April 2016.

**Entities:** `Vaisakhi List` (WORK), `2016` (DATE), `Smeep Kang` (PERSON), `Jimmy Shergill` (PERSON), `Shruti Sodhi` (PERSON), `Sunil Grover` (PERSON), `22 April 2016` (DATE)

**Relations:**

- [ ] `Vaisakhi List` --DIRECTED_BY--> `Smeep Kang`
- [ ] `Vaisakhi List` --RELEASED_IN--> `22 April 2016`
- [ ] `Jimmy Shergill` --ACTED_IN--> `Vaisakhi List`
- [ ] `Shruti Sodhi` --ACTED_IN--> `Vaisakhi List`
- [ ] `Sunil Grover` --ACTED_IN--> `Vaisakhi List`

_(3 relation(s) auto-reversed by domain/range repair)_


## 16. Sunil Grover

> Sunil Grover (born 3 August 1977) is an Indian actor and stand-up comedian He has acted in many comedy shows but gained popularity on the Comedy nights with Kapil Show, for his portrayal of a character called Gutthi. Other popular characters portrayed by him have been Dr. Mashoor Gulati and Rinku bhabhi on The Kapil Sharma Show

**Entities:** `Sunil Grover` (PERSON), `3 August 1977` (DATE), `Kapil Show` (WORK), `The Kapil Sharma Show` (WORK), `Gutthi` (WORK), `Dr. Mashoor Gulati` (WORK), `Rinku bhabhi` (WORK)

**Relations:**

- [ ] `Sunil Grover` --ACTED_IN--> `Kapil Show`
- [ ] `Sunil Grover` --ACTED_IN--> `The Kapil Sharma Show`
- [ ] `Sunil Grover` --ACTED_IN--> `Gutthi`
- [ ] `Sunil Grover` --ACTED_IN--> `Dr. Mashoor Gulati`
- [ ] `Sunil Grover` --ACTED_IN--> `Rinku bhabhi`

## 17. Twisted Fortune

> Twisted Fortune is a black comedy about a bumbling small-time crook (played by Charlie Murphy) who finds a bottle cap worth $1,000,000 while robbing a convenience store. The comedy also features Ike Barinholtz and Jordan Peele (both of "Mad TV"), supermodel Carol Alt, comedians Donnell Rawlings and Dave Attell, and actress Davida Williams. It was directed by comedian Victor Varnado ("End of Days"), who also acted in the movie. The screenplay was written by Jim Yoakum (who worked with Monty Python's Graham Chapman), and by Paul Sapiano. It was released in 2007 and is listed as having been filmed in New York City in the same year. It was distributed by Warner Bros.

**Entities:** `Twisted Fortune` (WORK), `2007` (DATE), `Charlie Murphy` (PERSON), `Ike Barinholtz` (PERSON), `Jordan Peele` (PERSON), `Carol Alt` (PERSON), `Donnell Rawlings` (PERSON), `Dave Attell` (PERSON), `Davida Williams` (PERSON), `Victor Varnado` (PERSON), `Jim Yoakum` (PERSON), `Paul Sapiano` (PERSON), `Monty Python` (ORGANIZATION), `Graham Chapman` (PERSON), `Warner Bros.` (ORGANIZATION), `New York City` (LOCATION)

**Relations:**

- [ ] `Twisted Fortune` --DIRECTED_BY--> `Victor Varnado`
- [ ] `Twisted Fortune` --RELEASED_IN--> `2007`
- [ ] `Charlie Murphy` --ACTED_IN--> `Twisted Fortune`
- [ ] `Ike Barinholtz` --ACTED_IN--> `Twisted Fortune`
- [ ] `Jordan Peele` --ACTED_IN--> `Twisted Fortune`
- [ ] `Carol Alt` --ACTED_IN--> `Twisted Fortune`
- [ ] `Donnell Rawlings` --ACTED_IN--> `Twisted Fortune`
- [ ] `Dave Attell` --ACTED_IN--> `Twisted Fortune`
- [ ] `Davida Williams` --ACTED_IN--> `Twisted Fortune`
- [ ] `Victor Varnado` --ACTED_IN--> `Twisted Fortune`
- [ ] `Jim Yoakum` --ACTED_IN--> `Twisted Fortune`
- [ ] `Jim Yoakum` --MEMBER_OF--> `Monty Python`
- [ ] `Jim Yoakum` --CREATED--> `Twisted Fortune`
- [ ] `Paul Sapiano` --CREATED--> `Twisted Fortune`

**Dropped by domain/range:**

- ~~`Twisted Fortune` --LOCATED_IN--> `New York City`~~ (source is WORK, expected EVENT/LOCATION/ORGANIZATION)
- ~~`Warner Bros.` --DIED_IN--> `New York City`~~ (source is ORGANIZATION, expected PERSON)

## 18. Charlie Murphy

> Charles Quinton Murphy (July 12, 1959 – April 12, 2017) was an American actor, comedian, and writer. Murphy was best known as a writer and cast member of the Comedy Central sketch-comedy series "Chappelle's Show". He was the older brother of comedian Eddie Murphy.

**Entities:** `Charles Quinton Murphy` (PERSON), `July 12, 1959` (DATE), `April 12, 2017` (DATE), `American` (LOCATION), `Comedy Central` (ORGANIZATION), `Chappelle's Show` (WORK), `Eddie Murphy` (PERSON)

**Relations:**

- [ ] `Charles Quinton Murphy` --BORN_ON--> `July 12, 1959`
- [ ] `Charles Quinton Murphy` --DIED_ON--> `April 12, 2017`
- [ ] `Charles Quinton Murphy` --NATIONALITY--> `American`
- [ ] `Chappelle's Show` --PART_OF--> `Comedy Central`
- [ ] `Charles Quinton Murphy` --ACTED_IN--> `Chappelle's Show`
- [ ] `Eddie Murphy` --SPOUSE_OF--> `Charles Quinton Murphy`

## 19. Bill Dudman

> Dudman was educated at King's College, Taunton; the University of Hull and Lincoln Theological College. After three years in the Royal Navy he was ordained Deacon in 1952; and Priest in 1953. After curacies at Shiregreen,Wombwell and Frodingham he was Industrial Chaplain to the Bishop of Lincoln from 1957 to 1971. He was Fourth Canon Residentiary of Lincoln Cathedral from 1971; and its Treasurer from 1975.

**Entities:** `Dudman` (PERSON), `King's College, Taunton` (ORGANIZATION), `University of Hull` (ORGANIZATION), `Lincoln Theological College` (ORGANIZATION), `Royal Navy` (ORGANIZATION), `Shiregreen` (LOCATION), `Wombwell` (LOCATION), `Frodingham` (LOCATION), `Bishop of Lincoln` (ORGANIZATION), `Lincoln Cathedral` (ORGANIZATION), `1952` (DATE), `1953` (DATE), `1957` (DATE), `1971` (DATE), `1975` (DATE)

**Relations:**

- [ ] `Dudman` --MEMBER_OF--> `Royal Navy`
- [ ] `Dudman` --MEMBER_OF--> `Bishop of Lincoln`
- [ ] `Dudman` --MEMBER_OF--> `Lincoln Cathedral`

**Dropped by domain/range:**

- ~~`Dudman` --ACTED_IN--> `King's College, Taunton`~~ (target is ORGANIZATION, expected WORK)
- ~~`Dudman` --ACTED_IN--> `University of Hull`~~ (target is ORGANIZATION, expected WORK)
- ~~`Dudman` --ACTED_IN--> `Lincoln Theological College`~~ (target is ORGANIZATION, expected WORK)
- ~~`Dudman` --BORN_IN--> `1952`~~ (target is DATE, expected LOCATION)
- ~~`Dudman` --BORN_IN--> `1953`~~ (target is DATE, expected LOCATION)
- ~~`Dudman` --BORN_IN--> `1957`~~ (target is DATE, expected LOCATION)
- ~~`Dudman` --BORN_IN--> `1971`~~ (target is DATE, expected LOCATION)
- ~~`Dudman` --BORN_IN--> `1975`~~ (target is DATE, expected LOCATION)
- ~~`Dudman` --MEMBER_OF--> `Shiregreen`~~ (target is LOCATION, expected ORGANIZATION)
- ~~`Dudman` --MEMBER_OF--> `Wombwell`~~ (target is LOCATION, expected ORGANIZATION)
- ~~`Dudman` --MEMBER_OF--> `Frodingham`~~ (target is LOCATION, expected ORGANIZATION)

## 20. Frodingham, Lincolnshire

> Frodingham was a hamlet in Lincolnshire which has grown into a suburb of Scunthorpe, North Lincolnshire. Although the village lay directly to the south of what is now Scunthorpe town centre, the name Frodingham is now often used to refer to the area directly to the north of the town centre.

**Entities:** `Frodingham` (LOCATION), `Lincolnshire` (LOCATION), `Scunthorpe` (LOCATION), `North Lincolnshire` (LOCATION)

**Relations:**

- [ ] `Frodingham` --PART_OF--> `North Lincolnshire`
- [ ] `Frodingham` --PART_OF--> `Lincolnshire`

## 21. The Hungry Hustlerz: Starvation Is Motivation

> The Hungry Hustlerz: Starvation Is Motivation is the fifth studio album by Afroman.

**Entities:** `The Hungry Hustlerz: Starvation Is Motivation` (WORK), `Afroman` (ORGANIZATION)

**Relations:**

- _none kept_

**Dropped by domain/range:**

- ~~`The Hungry Hustlerz: Starvation Is Motivation` --ACTED_IN--> `Afroman`~~ (source is WORK, expected PERSON)

## 22. Afroman

> Joseph Edgar Foreman (born July 28, 1974), better known by his stage name Afroman, is an American rapper and musician. He is best known for the hit single "Because I Got High". He was nominated for a Grammy award in 2002.

**Entities:** `Joseph Edgar Foreman` (PERSON), `Afroman` (PERSON), `Because I Got High` (WORK), `2002` (DATE), `Grammy` (EVENT)

**Relations:**

- [ ] `Joseph Edgar Foreman` --ACTED_IN--> `Because I Got High`
- [ ] `Because I Got High` --PART_OF--> `Grammy`
- [ ] `Joseph Edgar Foreman` --SPOUSE_OF--> `Afroman`

**Dropped by domain/range:**

- ~~`Joseph Edgar Foreman` --BORN_ON--> `July 28, 1974`~~ (target not in entity list)
- ~~`Joseph Edgar Foreman` --NATIONALITY--> `American`~~ (target not in entity list)

## 23. Twelfth United States Army Group

> The Twelfth United States Army Group was the largest and most powerful United States Army formation ever to take to the field. It controlled the majority of American forces on the Western Front in 1944 and 1945. It was commanded by General Omar Bradley with its headquarters established in London on 14 July 1944.

**Entities:** `The Twelfth United States Army Group` (ORGANIZATION), `General Omar Bradley` (PERSON), `London` (LOCATION), `14 July 1944` (DATE), `1944` (DATE), `1945` (DATE)

**Relations:**

- [ ] `The Twelfth United States Army Group` --FOUNDED_BY--> `General Omar Bradley`

**Dropped by domain/range:**

- ~~`The Twelfth United States Army Group` --CREATED--> `London`~~ (target is LOCATION, expected WORK)
- ~~`The Twelfth United States Army Group` --RELEASED_IN--> `1944`~~ (source is ORGANIZATION, expected EVENT/WORK)
- ~~`The Twelfth United States Army Group` --RELEASED_IN--> `1945`~~ (source is ORGANIZATION, expected EVENT/WORK)

## 24. Omar Bradley

> General of the Army Omar Nelson Bradley (February 12, 1893 – April 8, 1981), nicknamed "Brad", was a highly distinguished senior officer of the United States Army during and after World War II. Bradley was the first Chairman of the Joint Chiefs of Staff and oversaw the U.S. military's policy-making in the Korean War.

**Entities:** `General of the Army Omar Nelson Bradley` (PERSON), `February 12, 1893` (DATE), `April 8, 1981` (DATE), `Bradley` (PERSON), `United States Army` (ORGANIZATION), `World War II` (EVENT), `Korean War` (EVENT), `Chairman of the Joint Chiefs of Staff` (WORK)

**Relations:**

- [ ] `General of the Army Omar Nelson Bradley` --BORN_ON--> `February 12, 1893`
- [ ] `General of the Army Omar Nelson Bradley` --DIED_ON--> `April 8, 1981`
- [ ] `General of the Army Omar Nelson Bradley` --MEMBER_OF--> `United States Army`

_(1 relation(s) auto-reversed by domain/range repair)_


**Dropped by domain/range:**

- ~~`General of the Army Omar Nelson Bradley` --ACTED_IN--> `World War II`~~ (target is EVENT, expected WORK)
- ~~`General of the Army Omar Nelson Bradley` --ACTED_IN--> `Korean War`~~ (target is EVENT, expected WORK)
- ~~`General of the Army Omar Nelson Bradley` --NATIONALITY--> `United States Army`~~ (target is ORGANIZATION, expected LOCATION)

## 25. Lyman Sherwood

> Lyman Sherwood (August 5, 1802 Hoosick, Rensselaer County, New York – September 2, 1865 Lyons, Wayne County, New York) was an American lawyer and politician from New York.

**Entities:** `Lyman Sherwood` (PERSON), `August 5, 1802` (DATE), `Hoosick` (LOCATION), `Rensselaer County` (LOCATION), `New York` (LOCATION), `September 2, 1865` (DATE), `Lyons` (LOCATION), `Wayne County` (LOCATION)

**Relations:**

- [ ] `Lyman Sherwood` --BORN_ON--> `August 5, 1802`
- [ ] `Lyman Sherwood` --DIED_ON--> `September 2, 1865`
- [ ] `Lyman Sherwood` --BORN_IN--> `Hoosick`
- [ ] `Lyman Sherwood` --DIED_IN--> `Lyons`

## 26. Hoosick, New York

> Hoosick is a town in Rensselaer County, New York, United States. The population was 6,924 at the 2010 census. It was named from the Hoosic River.

**Entities:** 

**Relations:**

- _none kept_

## 27. Robert Holding

> Robert Earl Holding (November 29, 1926 – April 19, 2013) was an American businessman who owned Sinclair Oil Corporation, the Little America Hotels, the Grand America Hotel, the Westgate Hotel in San Diego, California (directed by Georg Hochfilzer), and two ski resorts, Sun Valley in central Idaho since 1977, and Snowbasin near Ogden, Utah, since 1984.

**Entities:** `Robert Earl Holding` (PERSON), `November 29, 1926` (DATE), `April 19, 2013` (DATE), `Sinclair Oil Corporation` (ORGANIZATION), `Little America Hotels` (ORGANIZATION), `Grand America Hotel` (WORK), `Westgate Hotel` (WORK), `Georg Hochfilzer` (PERSON), `Sun Valley` (LOCATION), `Idaho` (LOCATION), `Snowbasin` (LOCATION), `Ogden` (LOCATION), `Utah` (LOCATION)

**Relations:**

- [ ] `Robert Earl Holding` --BORN_ON--> `November 29, 1926`
- [ ] `Robert Earl Holding` --DIED_ON--> `April 19, 2013`
- [ ] `Robert Earl Holding` --ACTED_IN--> `Grand America Hotel`
- [ ] `Robert Earl Holding` --ACTED_IN--> `Westgate Hotel`
- [ ] `Robert Earl Holding` --MEMBER_OF--> `Sinclair Oil Corporation`
- [ ] `Robert Earl Holding` --MEMBER_OF--> `Little America Hotels`
- [ ] `Westgate Hotel` --DIRECTED_BY--> `Georg Hochfilzer`

_(1 relation(s) auto-reversed by domain/range repair)_


**Dropped by domain/range:**

- ~~`Robert Earl Holding` --MEMBER_OF--> `Grand America Hotel`~~ (target is WORK, expected ORGANIZATION)
- ~~`Robert Earl Holding` --MEMBER_OF--> `Westgate Hotel`~~ (target is WORK, expected ORGANIZATION)
- ~~`Robert Earl Holding` --MEMBER_OF--> `Sun Valley`~~ (target is LOCATION, expected ORGANIZATION)
- ~~`Robert Earl Holding` --MEMBER_OF--> `Snowbasin`~~ (target is LOCATION, expected ORGANIZATION)

## 28. Sinclair Oil Corporation

> Sinclair Oil Corporation is an American petroleum corporation, founded by Harry F. Sinclair on May 1, 1916, as the Sinclair Oil and Refining Corporation by combining the assets of 11 small petroleum companies. Originally a New York corporation, Sinclair Oil reincorporated in Wyoming in 1976. The corporation's logo features the silhouette of a large green dinosaur.

**Entities:** `Sinclair Oil Corporation` (ORGANIZATION), `Harry F. Sinclair` (PERSON), `May 1, 1916` (DATE), `Sinclair Oil and Refining Corporation` (WORK), `New York` (LOCATION), `Wyoming` (LOCATION)

**Relations:**

- [ ] `Sinclair Oil Corporation` --FOUNDED_BY--> `Harry F. Sinclair`
- [ ] `Sinclair Oil and Refining Corporation` --PART_OF--> `Sinclair Oil Corporation`

**Dropped by domain/range:**

- ~~`Sinclair Oil Corporation` --RELEASED_IN--> `May 1, 1916`~~ (source is ORGANIZATION, expected EVENT/WORK)
- ~~`Sinclair Oil Corporation` --RELEASED_IN--> `Wyoming`~~ (source is ORGANIZATION, expected EVENT/WORK)

## 29. On the Radio (Regina Spektor song)

> "On the Radio" is the first single from Regina Spektor's fourth album, "Begin to Hope". The chorus contains references to the song "November Rain" by Guns N' Roses.

**Entities:** `On the Radio` (WORK), `Regina Spektor` (PERSON), `Begin to Hope` (WORK), `November Rain` (WORK), `Guns N' Roses` (ORGANIZATION)

**Relations:**

- [ ] `Regina Spektor` --ACTED_IN--> `On the Radio`
- [ ] `Regina Spektor` --CREATED--> `Begin to Hope`
- [ ] `November Rain` --PART_OF--> `Guns N' Roses`

_(1 relation(s) auto-reversed by domain/range repair)_


## 30. November Rain

> "November Rain" is a power ballad by the American hard rock band Guns N' Roses. Written by the band's lead singer Axl Rose, the song was released as a single in 1992 from their third studio album, "Use Your Illusion I" (1991). It features a sweeping orchestral backing and is one of Guns N' Roses' longest songs.

**Entities:** `November Rain` (WORK), `Guns N' Roses` (ORGANIZATION), `Axl Rose` (PERSON), `1992` (DATE), `Use Your Illusion I` (WORK), `1991` (DATE)

**Relations:**

- [ ] `November Rain` --DIRECTED_BY--> `Axl Rose`
- [ ] `November Rain` --RELEASED_IN--> `1992`
- [ ] `Use Your Illusion I` --RELEASED_IN--> `1991`
- [ ] `Axl Rose` --ACTED_IN--> `November Rain`
- [ ] `Guns N' Roses` --CREATED--> `November Rain`
- [ ] `Guns N' Roses` --CREATED--> `Use Your Illusion I`
