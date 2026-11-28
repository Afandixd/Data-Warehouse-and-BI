-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Nov 28, 2026 at 07:18 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `dw_offshore_logistics`
--

-- --------------------------------------------------------

--
-- Table structure for table `dim_cluster`
--

CREATE TABLE `dim_cluster` (
  `cluster_key` int(11) NOT NULL,
  `cluster_id` int(11) NOT NULL,
  `cluster_name` varchar(100) DEFAULT NULL,
  `center_latitude` decimal(10,7) DEFAULT NULL,
  `center_longitude` decimal(10,7) DEFAULT NULL,
  `region_description` text DEFAULT NULL
) ;

-- --------------------------------------------------------

--
-- Table structure for table `dim_date`
--

CREATE TABLE `dim_date` (
  `date_key` int(11) NOT NULL,
  `full_date` date NOT NULL,
  `day_number` int(11) NOT NULL,
  `month_number` int(11) NOT NULL,
  `month_name` varchar(20) DEFAULT NULL,
  `quarter_number` int(11) NOT NULL,
  `year_number` int(11) NOT NULL,
  `day_name` varchar(20) DEFAULT NULL
) ;

-- --------------------------------------------------------

--
-- Table structure for table `dim_geography`
--

CREATE TABLE `dim_geography` (
  `geography_key` int(11) NOT NULL,
  `latitude` decimal(10,7) NOT NULL,
  `longitude` decimal(10,7) NOT NULL,
  `geographic_cell` varchar(100) DEFAULT NULL,
  `region_name` varchar(100) DEFAULT NULL
) ;

-- --------------------------------------------------------

--
-- Table structure for table `dim_lease`
--

CREATE TABLE `dim_lease` (
  `lease_key` int(11) NOT NULL,
  `lease_number` varchar(20) NOT NULL,
  `trim_lease_number` varchar(20) DEFAULT NULL,
  `max_water_depth_raw` decimal(12,2) DEFAULT NULL,
  `water_depth_unit` varchar(20) DEFAULT NULL,
  `max_water_depth_m` decimal(12,2) DEFAULT NULL,
  `water_depth_category` varchar(30) DEFAULT NULL
) ;

-- --------------------------------------------------------

--
-- Table structure for table `dim_production_scope`
--

CREATE TABLE `dim_production_scope` (
  `scope_key` int(11) NOT NULL,
  `scope_code` varchar(30) NOT NULL,
  `scope_name` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `dim_production_scope`
--

INSERT INTO `dim_production_scope` (`scope_key`, `scope_code`, `scope_name`) VALUES
(1, 'OVERALL', 'Overall Production'),
(2, 'DEEPWATER', 'Deepwater Production');

-- --------------------------------------------------------

--
-- Table structure for table `dim_vessel`
--

CREATE TABLE `dim_vessel` (
  `vessel_key` int(11) NOT NULL,
  `mmsi` varchar(20) NOT NULL,
  `imo` varchar(20) DEFAULT NULL,
  `call_sign` varchar(30) DEFAULT NULL,
  `vessel_name` varchar(100) DEFAULT NULL,
  `vessel_type` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `fact_ais_movement`
--

CREATE TABLE `fact_ais_movement` (
  `ais_key` bigint(20) NOT NULL,
  `date_key` int(11) NOT NULL,
  `vessel_key` int(11) NOT NULL,
  `geography_key` int(11) NOT NULL,
  `cluster_key` int(11) NOT NULL,
  `base_datetime` datetime(6) NOT NULL,
  `ping_count` int(11) NOT NULL DEFAULT 1,
  `sog_knots` decimal(10,2) DEFAULT NULL,
  `cog_degrees` decimal(10,2) DEFAULT NULL,
  `destination_distance_km` decimal(15,6) DEFAULT NULL,
  `eta_hours` decimal(15,6) DEFAULT NULL,
  `moving_flag` tinyint(1) NOT NULL,
  `stopped_flag` tinyint(1) NOT NULL,
  `eta_capped_flag` tinyint(1) DEFAULT NULL,
  `speed_valid_flag` tinyint(1) NOT NULL,
  `observed_vessel_type` int(11) DEFAULT NULL
) ;

-- --------------------------------------------------------

--
-- Table structure for table `fact_production_annual`
--

CREATE TABLE `fact_production_annual` (
  `annual_key` bigint(20) NOT NULL,
  `date_key` int(11) NOT NULL,
  `scope_key` int(11) NOT NULL,
  `annual_oil_production` decimal(20,2) DEFAULT NULL,
  `annual_gas_production` decimal(20,2) DEFAULT NULL
) ;

-- --------------------------------------------------------

--
-- Table structure for table `fact_production_monthly`
--

CREATE TABLE `fact_production_monthly` (
  `production_key` bigint(20) NOT NULL,
  `date_key` int(11) NOT NULL,
  `lease_key` int(11) NOT NULL,
  `oil_production` decimal(20,2) DEFAULT NULL,
  `gas_production` decimal(20,2) DEFAULT NULL,
  `condensate_production` decimal(20,2) DEFAULT NULL,
  `oil_well_gas_production` decimal(20,2) DEFAULT NULL,
  `water_production` decimal(20,2) DEFAULT NULL,
  `producing_well_count` int(11) DEFAULT NULL
) ;

--
-- Indexes for dumped tables
--

--
-- Indexes for table `dim_cluster`
--
ALTER TABLE `dim_cluster`
  ADD PRIMARY KEY (`cluster_key`),
  ADD UNIQUE KEY `cluster_id` (`cluster_id`);

--
-- Indexes for table `dim_date`
--
ALTER TABLE `dim_date`
  ADD PRIMARY KEY (`date_key`),
  ADD UNIQUE KEY `full_date` (`full_date`);

--
-- Indexes for table `dim_geography`
--
ALTER TABLE `dim_geography`
  ADD PRIMARY KEY (`geography_key`),
  ADD UNIQUE KEY `uq_geography` (`latitude`,`longitude`);

--
-- Indexes for table `dim_lease`
--
ALTER TABLE `dim_lease`
  ADD PRIMARY KEY (`lease_key`),
  ADD UNIQUE KEY `lease_number` (`lease_number`);

--
-- Indexes for table `dim_production_scope`
--
ALTER TABLE `dim_production_scope`
  ADD PRIMARY KEY (`scope_key`),
  ADD UNIQUE KEY `scope_code` (`scope_code`);

--
-- Indexes for table `dim_vessel`
--
ALTER TABLE `dim_vessel`
  ADD PRIMARY KEY (`vessel_key`),
  ADD UNIQUE KEY `mmsi` (`mmsi`);

--
-- Indexes for table `fact_ais_movement`
--
ALTER TABLE `fact_ais_movement`
  ADD PRIMARY KEY (`ais_key`),
  ADD UNIQUE KEY `uq_ais_observation` (`vessel_key`,`base_datetime`),
  ADD KEY `fk_ais_date` (`date_key`),
  ADD KEY `fk_ais_geography` (`geography_key`),
  ADD KEY `fk_ais_cluster` (`cluster_key`);

--
-- Indexes for table `fact_production_annual`
--
ALTER TABLE `fact_production_annual`
  ADD PRIMARY KEY (`annual_key`),
  ADD UNIQUE KEY `uq_annual_production` (`date_key`,`scope_key`),
  ADD KEY `fk_annual_scope` (`scope_key`);

--
-- Indexes for table `fact_production_monthly`
--
ALTER TABLE `fact_production_monthly`
  ADD PRIMARY KEY (`production_key`),
  ADD UNIQUE KEY `uq_monthly_production` (`date_key`,`lease_key`),
  ADD KEY `fk_monthly_lease` (`lease_key`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `dim_cluster`
--
ALTER TABLE `dim_cluster`
  MODIFY `cluster_key` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `dim_geography`
--
ALTER TABLE `dim_geography`
  MODIFY `geography_key` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `dim_lease`
--
ALTER TABLE `dim_lease`
  MODIFY `lease_key` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `dim_production_scope`
--
ALTER TABLE `dim_production_scope`
  MODIFY `scope_key` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT for table `dim_vessel`
--
ALTER TABLE `dim_vessel`
  MODIFY `vessel_key` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `fact_ais_movement`
--
ALTER TABLE `fact_ais_movement`
  MODIFY `ais_key` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `fact_production_annual`
--
ALTER TABLE `fact_production_annual`
  MODIFY `annual_key` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `fact_production_monthly`
--
ALTER TABLE `fact_production_monthly`
  MODIFY `production_key` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `fact_ais_movement`
--
ALTER TABLE `fact_ais_movement`
  ADD CONSTRAINT `fk_ais_cluster` FOREIGN KEY (`cluster_key`) REFERENCES `dim_cluster` (`cluster_key`),
  ADD CONSTRAINT `fk_ais_date` FOREIGN KEY (`date_key`) REFERENCES `dim_date` (`date_key`),
  ADD CONSTRAINT `fk_ais_geography` FOREIGN KEY (`geography_key`) REFERENCES `dim_geography` (`geography_key`),
  ADD CONSTRAINT `fk_ais_vessel` FOREIGN KEY (`vessel_key`) REFERENCES `dim_vessel` (`vessel_key`);

--
-- Constraints for table `fact_production_annual`
--
ALTER TABLE `fact_production_annual`
  ADD CONSTRAINT `fk_annual_date` FOREIGN KEY (`date_key`) REFERENCES `dim_date` (`date_key`),
  ADD CONSTRAINT `fk_annual_scope` FOREIGN KEY (`scope_key`) REFERENCES `dim_production_scope` (`scope_key`);

--
-- Constraints for table `fact_production_monthly`
--
ALTER TABLE `fact_production_monthly`
  ADD CONSTRAINT `fk_monthly_date` FOREIGN KEY (`date_key`) REFERENCES `dim_date` (`date_key`),
  ADD CONSTRAINT `fk_monthly_lease` FOREIGN KEY (`lease_key`) REFERENCES `dim_lease` (`lease_key`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
