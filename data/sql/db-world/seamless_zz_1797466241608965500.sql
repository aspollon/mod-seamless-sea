-- CoA 2026-12-24: applied again after seamless_ships.sql now makes the hulls this file copies.
-- Hull names and achievement text only. Ownership, fit, upgrades and saved layouts keep their keys.
UPDATE `creature_template` SET `name` = 'Alliance Frigate' WHERE `entry` = 9610011;
UPDATE `creature_template` SET `name` = 'Forsaken Heavy Frigate' WHERE `entry` = 9610012;
UPDATE `achievement_dbc` SET `Title_Lang_enUS` = REPLACE(`Title_Lang_enUS`, 'Frigate Captain', 'Tier IV Captain') WHERE `ID` IN (9903, 9904, 9919, 9921, 9939);
UPDATE `achievement_dbc` SET `Description_Lang_enUS` = REPLACE(`Description_Lang_enUS`, 'Frigate Captain', 'Tier IV Captain') WHERE `ID` IN (9903, 9904, 9919, 9921, 9939);
UPDATE `achievement_dbc` SET `Description_Lang_enUS` = REPLACE(`Description_Lang_enUS`, 'Buy a Frigate at a Shipwright.', 'Unlock Tier IV hulls at a Shipwright.') WHERE `ID` IN (9903, 9904, 9919, 9921, 9939);
UPDATE `achievement_dbc` SET `Title_Lang_enUS` = REPLACE(`Title_Lang_enUS`, 'Galleon Captain', 'Tier V Captain') WHERE `ID` IN (9903, 9904, 9919, 9921, 9939);
UPDATE `achievement_dbc` SET `Description_Lang_enUS` = REPLACE(`Description_Lang_enUS`, 'Galleon Captain', 'Tier V Captain') WHERE `ID` IN (9903, 9904, 9919, 9921, 9939);
UPDATE `achievement_dbc` SET `Description_Lang_enUS` = REPLACE(`Description_Lang_enUS`, 'Buy a Galleon at a Shipwright.', 'Unlock Tier V hulls at a Shipwright.') WHERE `ID` IN (9903, 9904, 9919, 9921, 9939);
UPDATE `achievement_dbc` SET `Description_Lang_enUS` = REPLACE(`Description_Lang_enUS`, 'Raise every upgrade of your Galleon', 'Raise every Tier V hull upgrade') WHERE `ID` IN (9903, 9904, 9919, 9921, 9939);
UPDATE `achievement_dbc` SET `Description_Lang_enUS` = REPLACE(`Description_Lang_enUS`, 'Mount six cannons on your Galleon.', 'Mount six cannons on a Tier V ship.') WHERE `ID` IN (9903, 9904, 9919, 9921, 9939);
