-- CoA 2026-12-24: applied again after seamless_ships.sql now makes the hulls this file copies.
-- Ship game (src/SeamlessShips.cpp): Retail-art hulls, cannon mounts, galleon decks, wrecks, pirates, sailing
-- materials, the hold and upgrade texts, the ship action bars and spell scripts. World DB.
-- Apply after seamless_ship_vehicles.sql, seamless_test_ship.sql, seamless_ships.sql, seamless_ship_spells.sql and
-- seamless_ships_dbc.sql (tools/stage_ships.py sql: spells, vehicles 914620-914625, displays 3630001-3630005,
-- achievements). A water-walking ship moves at speed_run x 7 yd/s (seamless_ships.sql): sloops ~27, galleons ~22.

-- Hulls 9610009-9610012 (SeamlessShips.h Hulls) on Retail art.
DELETE FROM `creature_template` WHERE `entry` BETWEEN 9610009 AND 9610012;
DROP TEMPORARY TABLE IF EXISTS `seamless_hull_tmp`;
CREATE TEMPORARY TABLE `seamless_hull_tmp` AS SELECT * FROM `creature_template` WHERE `entry` = 9610000;
UPDATE `seamless_hull_tmp` SET `entry` = 9610009, `name` = 'Kul Tiran Sloop', `VehicleId` = 914620,
    `speed_swim` = 5.6, `speed_run` = 3.8;
INSERT INTO `creature_template` SELECT * FROM `seamless_hull_tmp`;
UPDATE `seamless_hull_tmp` SET `entry` = 9610010, `name` = 'Nightborne Sloop', `VehicleId` = 914621;
INSERT INTO `creature_template` SELECT * FROM `seamless_hull_tmp`;
UPDATE `seamless_hull_tmp` SET `entry` = 9610011, `name` = 'Alliance Galleon', `VehicleId` = 914622,
    `speed_swim` = 4.7, `speed_run` = 3.2;
INSERT INTO `creature_template` SELECT * FROM `seamless_hull_tmp`;
UPDATE `seamless_hull_tmp` SET `entry` = 9610012, `name` = 'Forsaken Galleon', `VehicleId` = 914623;
INSERT INTO `creature_template` SELECT * FROM `seamless_hull_tmp`;

-- Galleon decks 9610026/9610027: unseen, unselectable vehicles in hull seat 1 holding 8 more passengers.
DELETE FROM `creature_template` WHERE `entry` IN (9610026, 9610027);
UPDATE `seamless_hull_tmp` SET `entry` = 9610026, `name` = 'Main Deck', `VehicleId` = 914624, `npcflag` = 0,
    `unit_flags` = `unit_flags` | 33554432, `speed_swim` = 1, `speed_run` = 1;
INSERT INTO `creature_template` SELECT * FROM `seamless_hull_tmp`;
UPDATE `seamless_hull_tmp` SET `entry` = 9610027, `VehicleId` = 914625;
INSERT INTO `creature_template` SELECT * FROM `seamless_hull_tmp`;

-- Wreck 9610040: floating wreckage of a sunk ship; salvaged from a ship's hold within 40 yards.
DELETE FROM `creature_template` WHERE `entry` = 9610040;
UPDATE `seamless_hull_tmp` SET `entry` = 9610040, `name` = 'Shipwreck', `subname` = 'Salvage from your Ship''s Hold',
    `VehicleId` = 0, `npcflag` = 0, `unit_flags` = 32768, `speed_swim` = 0.01, `speed_run` = 0.01;
INSERT INTO `creature_template` SELECT * FROM `seamless_hull_tmp`;

-- Pirates 9610050/9610051 (npc_seamless_pirate: passive, steers and fires by itself; health set by the script).
DELETE FROM `creature_template` WHERE `entry` IN (9610050, 9610051);
UPDATE `seamless_hull_tmp` SET `entry` = 9610050, `name` = 'Blackwater Sloop', `subname` = 'Pirates',
    `VehicleId` = 0, `npcflag` = 0, `unit_flags` = 32768, `faction` = 14, `minlevel` = 80, `maxlevel` = 80,
    `rank` = 1, `ScriptName` = 'npc_seamless_pirate', `speed_swim` = 5.0, `speed_run` = 3.4;
INSERT INTO `creature_template` SELECT * FROM `seamless_hull_tmp`;
UPDATE `seamless_hull_tmp` SET `entry` = 9610051, `name` = 'Blackwater Galleon', `speed_swim` = 4.4,
    `speed_run` = 3.0;
INSERT INTO `creature_template` SELECT * FROM `seamless_hull_tmp`;
DROP TEMPORARY TABLE `seamless_hull_tmp`;

-- Cannon mounts 9610020-9610025: copies of the Alliance Gunship Cannon (34929, vehicle 452); one entry per slot.
DELETE FROM `creature_template` WHERE `entry` BETWEEN 9610020 AND 9610025;
DROP TEMPORARY TABLE IF EXISTS `seamless_cannon_tmp`;
CREATE TEMPORARY TABLE `seamless_cannon_tmp` AS SELECT * FROM `creature_template` WHERE `entry` = 34929;
UPDATE `seamless_cannon_tmp` SET `entry` = 9610020, `name` = 'Ship''s Cannon', `subname` = NULL, `faction` = 35,
    `npcflag` = 16777216, `AIName` = '', `ScriptName` = '', `lootid` = 0, `gossip_menu_id` = 0, `VehicleId` = 452,
    `VerifiedBuild` = 0;
INSERT INTO `creature_template` SELECT * FROM `seamless_cannon_tmp`;
UPDATE `seamless_cannon_tmp` SET `entry` = 9610021; INSERT INTO `creature_template` SELECT * FROM `seamless_cannon_tmp`;
UPDATE `seamless_cannon_tmp` SET `entry` = 9610022; INSERT INTO `creature_template` SELECT * FROM `seamless_cannon_tmp`;
UPDATE `seamless_cannon_tmp` SET `entry` = 9610023; INSERT INTO `creature_template` SELECT * FROM `seamless_cannon_tmp`;
UPDATE `seamless_cannon_tmp` SET `entry` = 9610024; INSERT INTO `creature_template` SELECT * FROM `seamless_cannon_tmp`;
UPDATE `seamless_cannon_tmp` SET `entry` = 9610025; INSERT INTO `creature_template` SELECT * FROM `seamless_cannon_tmp`;
DROP TEMPORARY TABLE `seamless_cannon_tmp`;

DELETE FROM `creature_template_model` WHERE `CreatureID` BETWEEN 9610009 AND 9610051;
INSERT INTO `creature_template_model` (`CreatureID`, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability`,
    `VerifiedBuild`) VALUES
(9610009, 0, 3630001, 1, 1, 0),
(9610010, 0, 3630002, 1, 1, 0),
(9610011, 0, 3630003, 1, 1, 0),
(9610012, 0, 3630004, 1, 1, 0),
(9610020, 0, 29488, 1, 1, 0), (9610021, 0, 29488, 1, 1, 0), (9610022, 0, 29488, 1, 1, 0),
(9610023, 0, 29488, 1, 1, 0), (9610024, 0, 29488, 1, 1, 0), (9610025, 0, 29488, 1, 1, 0),
(9610026, 0, 11686, 1, 1, 0),
(9610027, 0, 11686, 1, 1, 0),
(9610040, 0, 29775, 1, 1, 0),
(9610050, 0, 3630001, 1, 1, 0),
(9610051, 0, 3630005, 1, 1, 0);

-- Boarding: every hull and cannon mount takes the Board click spell (spell_seamless_board picks the seat; a ship
-- flying its colours only takes its captain's group). Decks are boarded through their hull.
DELETE FROM `npc_spellclick_spells` WHERE `npc_entry` BETWEEN 9610001 AND 9610027;
INSERT INTO `npc_spellclick_spells` (`npc_entry`, `spell_id`, `cast_flags`, `user_type`) VALUES
(9610001, 963019, 1, 1), (9610002, 963019, 1, 1), (9610003, 963019, 1, 1), (9610004, 963019, 1, 1),
(9610005, 963019, 1, 1), (9610006, 963019, 1, 1), (9610007, 963019, 1, 1), (9610008, 963019, 1, 1),
(9610009, 963019, 1, 1), (9610010, 963019, 1, 1), (9610011, 963019, 1, 1), (9610012, 963019, 1, 1),
(9610020, 963019, 1, 1), (9610021, 963019, 1, 1), (9610022, 963019, 1, 1), (9610023, 963019, 1, 1),
(9610024, 963019, 1, 1), (9610025, 963019, 1, 1);

-- Helm action bars: Full Sail, Half Sail, Furl Sails, Ship's Hold; hulls with guns (tier 3+) add Bow Chaser and
-- Broadside. Cannon mounts: Fire Cannon, Chain Shot, Grapeshot.
DELETE FROM `creature_template_spell` WHERE `CreatureID` BETWEEN 9610001 AND 9610025;
INSERT INTO `creature_template_spell` (`CreatureID`, `Index`, `Spell`, `VerifiedBuild`) VALUES
(9610001, 0, 963003, 0), (9610001, 1, 963002, 0), (9610001, 2, 963001, 0), (9610001, 3, 963005, 0),
(9610002, 0, 963003, 0), (9610002, 1, 963002, 0), (9610002, 2, 963001, 0), (9610002, 3, 963005, 0),
(9610003, 0, 963003, 0), (9610003, 1, 963002, 0), (9610003, 2, 963001, 0), (9610003, 3, 963005, 0),
(9610004, 0, 963003, 0), (9610004, 1, 963002, 0), (9610004, 2, 963001, 0), (9610004, 3, 963005, 0),
(9610005, 0, 963003, 0), (9610005, 1, 963002, 0), (9610005, 2, 963001, 0), (9610005, 3, 963005, 0),
(9610006, 0, 963003, 0), (9610006, 1, 963002, 0), (9610006, 2, 963001, 0), (9610006, 3, 963005, 0),
(9610007, 0, 963003, 0), (9610007, 1, 963002, 0), (9610007, 2, 963001, 0), (9610007, 3, 963005, 0),
(9610007, 4, 963010, 0), (9610007, 5, 963011, 0),
(9610008, 0, 963003, 0), (9610008, 1, 963002, 0), (9610008, 2, 963001, 0), (9610008, 3, 963005, 0),
(9610008, 4, 963010, 0), (9610008, 5, 963011, 0),
(9610009, 0, 963003, 0), (9610009, 1, 963002, 0), (9610009, 2, 963001, 0), (9610009, 3, 963005, 0),
(9610009, 4, 963010, 0), (9610009, 5, 963011, 0),
(9610010, 0, 963003, 0), (9610010, 1, 963002, 0), (9610010, 2, 963001, 0), (9610010, 3, 963005, 0),
(9610010, 4, 963010, 0), (9610010, 5, 963011, 0),
(9610011, 0, 963003, 0), (9610011, 1, 963002, 0), (9610011, 2, 963001, 0), (9610011, 3, 963005, 0),
(9610011, 4, 963010, 0), (9610011, 5, 963011, 0),
(9610012, 0, 963003, 0), (9610012, 1, 963002, 0), (9610012, 2, 963001, 0), (9610012, 3, 963005, 0),
(9610012, 4, 963010, 0), (9610012, 5, 963011, 0),
(9610020, 0, 963017, 0), (9610020, 1, 963012, 0), (9610020, 2, 963018, 0),
(9610021, 0, 963017, 0), (9610021, 1, 963012, 0), (9610021, 2, 963018, 0),
(9610022, 0, 963017, 0), (9610022, 1, 963012, 0), (9610022, 2, 963018, 0),
(9610023, 0, 963017, 0), (9610023, 1, 963012, 0), (9610023, 2, 963018, 0),
(9610024, 0, 963017, 0), (9610024, 1, 963012, 0), (9610024, 2, 963018, 0),
(9610025, 0, 963017, 0), (9610025, 1, 963012, 0), (9610025, 2, 963018, 0);

DELETE FROM `spell_script_names` WHERE `spell_id` IN (963005, 963010, 963011, 963012, 963015, 963017, 963018, 963019,
    963020);
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`) VALUES
(963005, 'spell_seamless_ships_hold'),
(963010, 'spell_seamless_cannon'),
(963011, 'spell_seamless_broadside'),
(963012, 'spell_seamless_cannon'),
(963015, 'spell_seamless_cannon'),
(963017, 'spell_seamless_cannon'),
(963018, 'spell_seamless_cannon'),
(963019, 'spell_seamless_board'),
(963020, 'spell_seamless_cannon');

-- Sailing materials: Salvaged Timber (Shipwrights sell it; pirates and kills drop it) and Pirate Doubloons.
DELETE FROM `item_template` WHERE `entry` IN (961051, 961052);
INSERT INTO `item_template` (`entry`, `class`, `subclass`, `SoundOverrideSubclass`, `name`, `displayid`, `Quality`,
    `BuyPrice`, `SellPrice`, `InventoryType`, `AllowableClass`, `AllowableRace`, `ItemLevel`, `maxcount`, `stackable`,
    `bonding`, `Material`, `description`) VALUES
(961051, 7, 11, -1, 'Salvaged Timber', 21102, 1, 0, 500, 0, -1, -1, 1, 0, 200, 0, 2,
 'Sound planks for patching hulls and paying shipwrights.'),
(961052, 15, 0, -1, 'Pirate Doubloon', 32278, 3, 0, 0, 0, -1, -1, 1, 0, 1000, 0, 1,
 'Struck in no mint you have heard of. Shipwrights take them for their finest work.');

DELETE FROM `npc_text` WHERE `ID` IN (9610101, 9610102);
INSERT INTO `npc_text` (`ID`, `text0_0`, `text0_1`, `Probability0`) VALUES
(9610101,
 'The hold creaks around you: cargo lashed down, spare timber for the hull, and the ship''s colours in their locker.',
 'The hold creaks around you: cargo lashed down, spare timber for the hull, and the ship''s colours in their locker.', 1),
(9610102,
 'Every refit is for the whole fleet of that hull size, on every character of your account.',
 'Every refit is for the whole fleet of that hull size, on every character of your account.', 1);
