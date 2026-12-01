"""Event pool: (title, year, display date). Negative year = BCE.
Append new events to the END of the list so existing puzzle history stays stable."""
EVENTS = [
    ("Julius Caesar is assassinated in Rome", -44, "March 15, 44 BCE"),
    ("Mount Vesuvius buries Pompeii", 79, "August 24, 79 CE"),
    ("The last Western Roman emperor is deposed", 476, "September 4, 476"),
    ("William the Conqueror wins the Battle of Hastings", 1066, "October 14, 1066"),
    ("King John seals the Magna Carta", 1215, "June 15, 1215"),
    ("Constantinople falls to the Ottomans", 1453, "May 29, 1453"),
    ("Columbus reaches the Americas", 1492, "October 12, 1492"),
    ("Martin Luther posts his 95 Theses", 1517, "October 31, 1517"),
    ("The Spanish Armada is defeated", 1588, "August 8, 1588"),
    ("The Mayflower reaches Cape Cod", 1620, "November 11, 1620"),
    ("The Great Fire of London begins", 1666, "September 2, 1666"),
    ("Newton publishes the Principia", 1687, "July 5, 1687"),
    ("The Declaration of Independence is adopted", 1776, "July 4, 1776"),
    ("The Bastille is stormed in Paris", 1789, "July 14, 1789"),
    ("The Rosetta Stone is discovered", 1799, "July 1799"),
    ("The United States buys the Louisiana Territory", 1803, "April 30, 1803"),
    ("Napoleon is defeated at Waterloo", 1815, "June 18, 1815"),
    ("Darwin publishes On the Origin of Species", 1859, "November 24, 1859"),
    ("The Emancipation Proclamation takes effect", 1863, "January 1, 1863"),
    ("Lincoln is shot at Ford's Theatre", 1865, "April 14, 1865"),
    ("The Suez Canal opens", 1869, "November 17, 1869"),
    ("The Statue of Liberty is dedicated", 1886, "October 28, 1886"),
    ("The Wright brothers make the first powered flight", 1903, "December 17, 1903"),
    ("The Titanic sinks", 1912, "April 15, 1912"),
    ("The Panama Canal opens to ships", 1914, "August 15, 1914"),
    ("The Bolsheviks seize power in Petrograd", 1917, "November 7, 1917"),
    ("Armistice ends fighting in World War I", 1918, "November 11, 1918"),
    ("The Treaty of Versailles is signed", 1919, "June 28, 1919"),
    ("Lindbergh completes the first solo transatlantic flight", 1927, "May 21, 1927"),
    ("Fleming notices penicillin's effect", 1928, "September 1928"),
    ("The Wall Street Crash begins", 1929, "October 29, 1929"),
    ("The Hindenburg burns at Lakehurst", 1937, "May 6, 1937"),
    ("Japan attacks Pearl Harbor", 1941, "December 7, 1941"),
    ("Allied troops land on D-Day", 1944, "June 6, 1944"),
    ("An atomic bomb is dropped on Hiroshima", 1945, "August 6, 1945"),
    ("India gains independence", 1947, "August 15, 1947"),
    ("Sputnik 1 is launched", 1957, "October 4, 1957"),
    ("Yuri Gagarin becomes the first human in space", 1961, "April 12, 1961"),
    ("Construction of the Berlin Wall begins", 1961, "August 13, 1961"),
    ("The Cuban Missile Crisis begins", 1962, "October 16, 1962"),
    ("President Kennedy is assassinated", 1963, "November 22, 1963"),
    ("Apollo 11 lands on the Moon", 1969, "July 20, 1969"),
    ("The Watergate break-in occurs", 1972, "June 17, 1972"),
    ("Saigon falls", 1975, "April 30, 1975"),
    ("Space Shuttle Challenger breaks apart", 1986, "January 28, 1986"),
    ("The Chernobyl reactor explodes", 1986, "April 26, 1986"),
    ("The Berlin Wall falls", 1989, "November 9, 1989"),
    ("Nelson Mandela walks free", 1990, "February 11, 1990"),
    ("The Hubble Space Telescope is launched", 1990, "April 24, 1990"),
    ("The Soviet Union is dissolved", 1991, "December 26, 1991"),
    ("CERN releases the World Wide Web into the public domain", 1993, "April 30, 1993"),
    ("Dolly the sheep is born", 1996, "July 5, 1996"),
    ("Google is founded", 1998, "September 4, 1998"),
    ("The September 11 attacks", 2001, "September 11, 2001"),
    ("Euro coins and notes enter circulation", 2002, "January 1, 2002"),
    ("Facebook launches at Harvard", 2004, "February 4, 2004"),
    ("Steve Jobs unveils the iPhone", 2007, "January 9, 2007"),
    ("The Bitcoin whitepaper is published", 2008, "October 31, 2008"),
    ("Barack Obama is inaugurated", 2009, "January 20, 2009"),
    ("The Higgs boson discovery is announced", 2012, "July 4, 2012"),
    ("The UK votes to leave the European Union", 2016, "June 23, 2016"),
    ("The WHO declares COVID-19 a pandemic", 2020, "March 11, 2020"),
    ("The James Webb Space Telescope launches", 2021, "December 25, 2021"),
]


def _load_more():
    """Extra events from events_more.txt, one 'year|title' per line (append-only)."""
    import os
    seen = {e[0] for e in EVENTS}
    path = os.path.join(os.path.dirname(__file__), "events_more.txt")
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "|" not in line:
                continue
            y, title = line.split("|", 1)
            y = int(y)
            if title in seen:
                continue
            seen.add(title)
            EVENTS.append((title, y, "%d BCE" % -y if y < 0 else str(y)))


_load_more()
