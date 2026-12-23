# Auto-extracted exact SQL queries from Run_Queries.R

QUERIES = {}
QUERIES["Table_8_hgpID_transportID_costs"] = """SELECT hgpID_transportID.hgpID,
  hgpID_transportID.transport_type_ID,
        Table_15_Transport_Type_costs.transport_type_definition,
	Table_15_Transport_Type_costs.maximum_of_total_time,
	Table_15_Transport_Type_costs.minimum_distance_used,
	Table_15_Transport_Type_costs.maximum_distance_used,
	Table_15_Transport_Type_costs.wait_time_per_full_travel,
	Table_15_Transport_Type_costs.speed_of_transport_type,
	Table_15_Transport_Type_costs.fixed_costs_per_transport_type,
	Table_15_Transport_Type_costs.per_km_costs_per_transport_type,
	Table_15_Transport_Type_costs.per_person_costs_per_transport_type,
	Table_15_Transport_Type_costs.per_km_en_per_person_costs_per_transport_type,
	Table_14_hgpID_groups_types.household_types,
	Table_14_hgpID_groups_types.household_types_definition, Table_14_hgpID_groups_types.group_types,
	Table_14_hgpID_groups_types.group_types_definition, Table_14_hgpID_groups_types.number_of_groups,
	Table_14_hgpID_groups_types.age_of_adults, Table_14_hgpID_groups_types.number_of_adults,
	Table_14_hgpID_groups_types.number_of_children, Table_14_hgpID_groups_types.age_of_the_child,
	Table_14_hgpID_groups_types.number_of_persons, Table_14_hgpID_groups_types.dog
FROM Table_15_Transport_Type_costs
INNER JOIN (hgpID_transportID
INNER JOIN Table_14_hgpID_groups_types ON hgpID_transportID.hgpID = Table_14_hgpID_groups_types.hgpID) ON
	Table_15_Transport_Type_costs.transport_type_ID = hgpID_transportID.transport_type_ID
	GROUP BY hgpID_transportID.hgpID, hgpID_transportID.transport_type_ID,
	Table_15_Transport_Type_costs.transport_type_definition,
	Table_15_Transport_Type_costs.maximum_of_total_time,
	Table_15_Transport_Type_costs.minimum_distance_used,
	Table_15_Transport_Type_costs.maximum_distance_used,
	Table_15_Transport_Type_costs.wait_time_per_full_travel,
	Table_15_Transport_Type_costs.speed_of_transport_type,
	Table_15_Transport_Type_costs.fixed_costs_per_transport_type,
	Table_15_Transport_Type_costs.per_km_costs_per_transport_type,
	Table_15_Transport_Type_costs.per_person_costs_per_transport_type,
	Table_15_Transport_Type_costs.per_km_en_per_person_costs_per_transport_type,
	Table_14_hgpID_groups_types.household_types,
	Table_14_hgpID_groups_types.household_types_definition, Table_14_hgpID_groups_types.group_types,
	Table_14_hgpID_groups_types.group_types_definition, Table_14_hgpID_groups_types.number_of_groups,
	Table_14_hgpID_groups_types.age_of_adults, Table_14_hgpID_groups_types.number_of_adults,
	Table_14_hgpID_groups_types.number_of_children, Table_14_hgpID_groups_types.age_of_the_child,
	Table_14_hgpID_groups_types.number_of_persons, Table_14_hgpID_groups_types.dog;"""

QUERIES["RecrID_activities_costs_prices"] = """SELECT Table_2_RecrID_type_coordinates_prices.RecrID,
    Table_3_RecrID_activity_pattern.activity_pattern,
    Table_2_RecrID_type_coordinates_prices.recreation_areas,
    Table_3_RecrID_activity_pattern.activity_pattern_definition,
    Table_3_RecrID_activity_pattern.period,
    Table_2_RecrID_type_coordinates_prices.Latitude_in_degrees,
    Table_2_RecrID_type_coordinates_prices.Longitude_in_degrees,
    Table_2_RecrID_type_coordinates_prices.type_of_recreation_areas,
    Table_2_RecrID_type_coordinates_prices.type_of_recreation_areas_definition,
    Table_2_RecrID_type_coordinates_prices.price_of_sights_or_park_per_adult,
    Table_2_RecrID_type_coordinates_prices.price_of_sights_or_park_per_child,
    Table_2_RecrID_type_coordinates_prices.price_of_sights_or_park_per_dog,
    Table_2_RecrID_type_coordinates_prices.price_of_parking,
    Table_5_activities_definition_costs.fixed_costs_per_activity,
    Table_5_activities_definition_costs.costs_per_hour_per_activity,
    Table_5_activities_definition_costs.costs_per_person_per_activity,
    Table_5_activities_definition_costs.costs_per_hour_and_person_per_activity
FROM Table_5_activities_definition_costs
INNER JOIN (Table_2_RecrID_type_coordinates_prices
INNER JOIN Table_3_RecrID_activity_pattern ON Table_2_RecrID_type_coordinates_prices.RecrID = Table_3_RecrID_activity_pattern.RecrID) ON Table_5_activities_definition_costs.activity_pattern = Table_3_RecrID_activity_pattern.activity_pattern
    GROUP BY Table_2_RecrID_type_coordinates_prices.RecrID,
    Table_3_RecrID_activity_pattern.activity_pattern,
    Table_2_RecrID_type_coordinates_prices.recreation_areas,
    Table_3_RecrID_activity_pattern.activity_pattern_definition,
    Table_3_RecrID_activity_pattern.period,
    Table_2_RecrID_type_coordinates_prices.Latitude_in_degrees,
    Table_2_RecrID_type_coordinates_prices.Longitude_in_degrees,
    Table_2_RecrID_type_coordinates_prices.type_of_recreation_areas,
    Table_2_RecrID_type_coordinates_prices.type_of_recreation_areas_definition,
    Table_2_RecrID_type_coordinates_prices.price_of_sights_or_park_per_adult,
    Table_2_RecrID_type_coordinates_prices.price_of_sights_or_park_per_child,
    Table_2_RecrID_type_coordinates_prices.price_of_sights_or_park_per_dog,
    Table_2_RecrID_type_coordinates_prices.price_of_parking,
    Table_5_activities_definition_costs.fixed_costs_per_activity,
    Table_5_activities_definition_costs.costs_per_hour_per_activity,
    Table_5_activities_definition_costs.costs_per_person_per_activity,
    Table_5_activities_definition_costs.costs_per_hour_and_person_per_activity
    ORDER BY Table_2_RecrID_type_coordinates_prices.RecrID,
    Table_3_RecrID_activity_pattern.activity_pattern;"""

QUERIES["zip_code_hgpID_budget"] = """SELECT Table_7_zip_hgpID_budget.hgpID,
    Table_7_zip_hgpID_budget.zip_code,
    Table_7_zip_hgpID_budget.ID_origin_area,
    Table_7_zip_hgpID_budget.household_types,
    Table_7_zip_hgpID_budget.household_types_definition,
    Table_7_zip_hgpID_budget.group_types,
    Table_7_zip_hgpID_budget.group_types_definition,
    Table_7_zip_hgpID_budget.number_of_groups,
    Table_7_zip_hgpID_budget.number_of_adults,
    Table_7_zip_hgpID_budget.number_of_children,
    Table_7_zip_hgpID_budget.number_of_persons,
    Table_7_zip_hgpID_budget.dog,
    Table_14_hgpID_groups_types.age_of_adults,
    Table_14_hgpID_groups_types.age_of_the_child,
    Table_16_hgpID_min_max_budgets.household_types_budget_per_year,
    Table_16_hgpID_min_max_budgets.maximum_budget_per_day,
    Table_16_hgpID_min_max_budgets.maximum_budget_per_year, Table_16_hgpID_min_max_budgets.Year
    FROM (Table_14_hgpID_groups_types INNER JOIN Table_7_zip_hgpID_budget ON
    Table_14_hgpID_groups_types.hgpID = Table_7_zip_hgpID_budget.hgpID) INNER JOIN
    Table_16_hgpID_min_max_budgets ON (Table_16_hgpID_min_max_budgets.hgpID =
    Table_7_zip_hgpID_budget.hgpID) AND (Table_14_hgpID_groups_types.hgpID =
    Table_16_hgpID_min_max_budgets.hgpID)
    GROUP BY Table_7_zip_hgpID_budget.hgpID, Table_7_zip_hgpID_budget.zip_code,
    Table_7_zip_hgpID_budget.ID_origin_area, Table_7_zip_hgpID_budget.household_types,
    Table_7_zip_hgpID_budget.household_types_definition, Table_7_zip_hgpID_budget.group_types,
    Table_7_zip_hgpID_budget.group_types_definition, Table_7_zip_hgpID_budget.number_of_groups,
    Table_7_zip_hgpID_budget.number_of_adults, Table_7_zip_hgpID_budget.number_of_children,
    Table_7_zip_hgpID_budget.number_of_persons, Table_7_zip_hgpID_budget.dog,
    Table_14_hgpID_groups_types.age_of_adults, Table_14_hgpID_groups_types.age_of_the_child,
    Table_16_hgpID_min_max_budgets.household_types_budget_per_year,
    Table_16_hgpID_min_max_budgets.maximum_budget_per_day,
    Table_16_hgpID_min_max_budgets.maximum_budget_per_year, Table_16_hgpID_min_max_budgets.Year
    ORDER BY Table_7_zip_hgpID_budget.hgpID, Table_7_zip_hgpID_budget.zip_code;"""

QUERIES["zip_code_Recr_hgpID"] = """SELECT zip_code_hgpID_budget.hgpID,
    Table_9_zip_code_RecrID_distances.zip_code,
    Table_9_zip_code_RecrID_distances.RecrID,
    Table_8_hgpID_transportID_costs.transport_type_ID,
    Table_9_zip_code_RecrID_distances.recreation_areas,
    Table_8_hgpID_transportID_costs.transport_type_definition,
    zip_code_hgpID_budget.household_types,
    zip_code_hgpID_budget.household_types_definition,
    zip_code_hgpID_budget.group_types,
    zip_code_hgpID_budget.group_types_definition,
    Table_8_hgpID_transportID_costs.minimum_distance_used,
    Table_8_hgpID_transportID_costs.maximum_distance_used,
    Table_9_zip_code_RecrID_distances.distances_km,
    zip_code_hgpID_budget.number_of_adults,
    zip_code_hgpID_budget.number_of_children,
    zip_code_hgpID_budget.number_of_persons,
    zip_code_hgpID_budget.number_of_groups,
    zip_code_hgpID_budget.household_types_budget_per_year,
    zip_code_hgpID_budget.maximum_budget_per_day,
    zip_code_hgpID_budget.maximum_budget_per_year,
    zip_code_hgpID_budget.dog,
    zip_code_hgpID_budget.Year,
    Table_9_zip_code_RecrID_distances.transport_travel_time_sec,
    Table_9_zip_code_RecrID_distances.transport_speed_km_per_hour,
    Table_8_hgpID_transportID_costs.maximum_of_total_time,
    Table_8_hgpID_transportID_costs.wait_time_per_full_travel,
    Table_8_hgpID_transportID_costs.speed_of_transport_type,
    Table_8_hgpID_transportID_costs.fixed_costs_per_transport_type,
    Table_8_hgpID_transportID_costs.per_km_costs_per_transport_type,
    Table_8_hgpID_transportID_costs.per_person_costs_per_transport_type,
    Table_8_hgpID_transportID_costs.per_km_en_per_person_costs_per_transport_type,
    [distances_km]*2*[per_km_costs_per_transport_type] AS fuel_cost_total
    FROM (Table_8_hgpID_transportID_costs INNER JOIN (Table_9_zip_code_RecrID_distances INNER JOIN zip_code_hgpID_budget ON Table_9_zip_code_RecrID_distances.zip_code = zip_code_hgpID_budget.zip_code) ON (Table_8_hgpID_transportID_costs.hgpID = zip_code_hgpID_budget.hgpID) AND (Table_8_hgpID_transportID_costs.transport_type_ID = Table_9_zip_code_RecrID_distances.transport_type_ID) AND (Table_8_hgpID_transportID_costs.transport_type_ID = Table_9_zip_code_RecrID_distances.transport_type_ID) AND (Table_8_hgpID_transportID_costs.transport_type_ID = Table_9_zip_code_RecrID_distances.transport_type_ID)) INNER JOIN hgpID_transportID ON (Table_8_hgpID_transportID_costs.transport_type_ID = hgpID_transportID.transport_type_ID) AND (zip_code_hgpID_budget.hgpID = hgpID_transportID.hgpID) AND (Table_8_hgpID_transportID_costs.hgpID = hgpID_transportID.hgpID) AND (Table_9_zip_code_RecrID_distances.transport_type_ID = hgpID_transportID.transport_type_ID)
    GROUP BY zip_code_hgpID_budget.hgpID,
    Table_9_zip_code_RecrID_distances.zip_code,
    Table_9_zip_code_RecrID_distances.RecrID,
    Table_8_hgpID_transportID_costs.transport_type_ID,
    Table_9_zip_code_RecrID_distances.recreation_areas,
    Table_8_hgpID_transportID_costs.transport_type_definition,
    zip_code_hgpID_budget.household_types,
    zip_code_hgpID_budget.household_types_definition,
    zip_code_hgpID_budget.group_types,
    zip_code_hgpID_budget.group_types_definition,
    Table_8_hgpID_transportID_costs.minimum_distance_used,
    Table_8_hgpID_transportID_costs.maximum_distance_used,
    Table_9_zip_code_RecrID_distances.distances_km,
    zip_code_hgpID_budget.number_of_adults,
    zip_code_hgpID_budget.number_of_children,
    zip_code_hgpID_budget.number_of_persons,
    zip_code_hgpID_budget.number_of_groups,
    zip_code_hgpID_budget.household_types_budget_per_year,
    zip_code_hgpID_budget.maximum_budget_per_day,
    zip_code_hgpID_budget.maximum_budget_per_year,
    zip_code_hgpID_budget.dog, zip_code_hgpID_budget.Year,
    Table_9_zip_code_RecrID_distances.transport_travel_time_sec,
    Table_9_zip_code_RecrID_distances.transport_speed_km_per_hour,
    Table_8_hgpID_transportID_costs.maximum_of_total_time,
    Table_8_hgpID_transportID_costs.wait_time_per_full_travel,
    Table_8_hgpID_transportID_costs.speed_of_transport_type,
    Table_8_hgpID_transportID_costs.fixed_costs_per_transport_type,
    Table_8_hgpID_transportID_costs.per_km_costs_per_transport_type,
    Table_8_hgpID_transportID_costs.per_person_costs_per_transport_type,
    Table_8_hgpID_transportID_costs.per_km_en_per_person_costs_per_transport_type
    HAVING (((Table_9_zip_code_RecrID_distances.distances_km)>=[minimum_distance_used] And (Table_9_zip_code_RecrID_distances.distances_km)<=[maximum_distance_used]))
    ORDER BY zip_code_hgpID_budget.hgpID,
    Table_9_zip_code_RecrID_distances.zip_code,
    Table_9_zip_code_RecrID_distances.RecrID,
    Table_8_hgpID_transportID_costs.transport_type_ID;"""

QUERIES["hgpID_Recr_activities_costs"] = """SELECT Table_10_hgpId_activity_time.hgpID,
    RecrID_activities_costs_prices.RecrID,
    Table_10_hgpId_activity_time.activity_pattern,
    Time_segment_selected.Time_segment,
    RecrID_activities_costs_prices.activity_pattern_definition,
    Table_10_hgpId_activity_time.household_types,
    Table_10_hgpId_activity_time.household_types_definition,
    Table_10_hgpId_activity_time.group_types,
    Table_10_hgpId_activity_time.group_types_definition,
    Table_10_hgpId_activity_time.minimum_number_of_times_per_activity,
    Table_10_hgpId_activity_time.maximum_number_of_times_per_activity,
    Table_10_hgpId_activity_time.to_spend_minimum_time_per_activity,
    Table_10_hgpId_activity_time.to_spend_maximum_time_per_activity,
    RecrID_activities_costs_prices.recreation_areas,
    RecrID_activities_costs_prices.period,
    RecrID_activities_costs_prices.Latitude_in_degrees,
    RecrID_activities_costs_prices.Longitude_in_degrees,
    RecrID_activities_costs_prices.type_of_recreation_areas,
    RecrID_activities_costs_prices.type_of_recreation_areas_definition,
    RecrID_activities_costs_prices.price_of_sights_or_park_per_adult,
    RecrID_activities_costs_prices.price_of_sights_or_park_per_child,
    RecrID_activities_costs_prices.price_of_sights_or_park_per_dog,
    RecrID_activities_costs_prices.price_of_parking,
    RecrID_activities_costs_prices.fixed_costs_per_activity,
    RecrID_activities_costs_prices.costs_per_hour_per_activity,
    RecrID_activities_costs_prices.costs_per_person_per_activity,
    RecrID_activities_costs_prices.costs_per_hour_and_person_per_activity,
    Time_segment_selected.number_available_per_time_segment,
    Time_segment_selected.Time_available_per_time_segment
FROM (Table_10_hgpId_activity_time
INNER JOIN RecrID_activities_costs_prices ON Table_10_hgpId_activity_time.activity_pattern = RecrID_activities_costs_prices.activity_pattern) INNER JOIN Time_segment_selected ON RecrID_activities_costs_prices.RecrID = Time_segment_selected.RecrID
    GROUP BY Table_10_hgpId_activity_time.hgpID,
    RecrID_activities_costs_prices.RecrID,
    Table_10_hgpId_activity_time.activity_pattern,
    Time_segment_selected.Time_segment,
    RecrID_activities_costs_prices.activity_pattern_definition,
    Table_10_hgpId_activity_time.household_types,
    Table_10_hgpId_activity_time.household_types_definition,
    Table_10_hgpId_activity_time.group_types,
    Table_10_hgpId_activity_time.group_types_definition,
    Table_10_hgpId_activity_time.minimum_number_of_times_per_activity,
    Table_10_hgpId_activity_time.maximum_number_of_times_per_activity,
    Table_10_hgpId_activity_time.to_spend_minimum_time_per_activity,
    Table_10_hgpId_activity_time.to_spend_maximum_time_per_activity,
    RecrID_activities_costs_prices.recreation_areas,
    RecrID_activities_costs_prices.period,
    RecrID_activities_costs_prices.Latitude_in_degrees,
    RecrID_activities_costs_prices.Longitude_in_degrees,
    RecrID_activities_costs_prices.type_of_recreation_areas,
    RecrID_activities_costs_prices.type_of_recreation_areas_definition,
    RecrID_activities_costs_prices.price_of_sights_or_park_per_adult,
    RecrID_activities_costs_prices.price_of_sights_or_park_per_child,
    RecrID_activities_costs_prices.price_of_sights_or_park_per_dog,
    RecrID_activities_costs_prices.price_of_parking,
    RecrID_activities_costs_prices.fixed_costs_per_activity,
    RecrID_activities_costs_prices.costs_per_hour_per_activity,
    RecrID_activities_costs_prices.costs_per_person_per_activity,
    RecrID_activities_costs_prices.costs_per_hour_and_person_per_activity,
    Time_segment_selected.number_available_per_time_segment,
    Time_segment_selected.Time_available_per_time_segment
    ORDER BY Table_10_hgpId_activity_time.hgpID,
    RecrID_activities_costs_prices.RecrID,
    Table_10_hgpId_activity_time.activity_pattern,
    Time_segment_selected.Time_segment"""

QUERIES["zip_code_Recr_hgpID_transport_costs"] = """SELECT zip_code_Recr_hgpID.hgpID,
    zip_code_Recr_hgpID.RecrID,
    zip_code_Recr_hgpID.zip_code,
    zip_code_Recr_hgpID.transport_type_ID,
    zip_code_Recr_hgpID.transport_type_definition,
    zip_code_Recr_hgpID.recreation_areas,
    zip_code_Recr_hgpID.household_types,
    zip_code_Recr_hgpID.household_types_definition,
    zip_code_Recr_hgpID.group_types,
    zip_code_Recr_hgpID.group_types_definition,
    zip_code_Recr_hgpID.dog,
    zip_code_Recr_hgpID.Year,
    zip_code_Recr_hgpID.distances_km,
    zip_code_Recr_hgpID.transport_travel_time_sec,
    zip_code_Recr_hgpID.transport_speed_km_per_hour,
    zip_code_Recr_hgpID.household_types_budget_per_year,
    zip_code_Recr_hgpID.maximum_budget_per_day,
    zip_code_Recr_hgpID.maximum_budget_per_year,
    zip_code_Recr_hgpID.number_of_adults,
    zip_code_Recr_hgpID.number_of_children,
    zip_code_Recr_hgpID.number_of_persons,
    zip_code_Recr_hgpID.number_of_groups,
    zip_code_Recr_hgpID.maximum_of_total_time,
    zip_code_Recr_hgpID.wait_time_per_full_travel,
    zip_code_Recr_hgpID.minimum_distance_used,
    zip_code_Recr_hgpID.maximum_distance_used,
    zip_code_Recr_hgpID.fixed_costs_per_transport_type,
    zip_code_Recr_hgpID.per_km_costs_per_transport_type,
    zip_code_Recr_hgpID.per_person_costs_per_transport_type,
    zip_code_Recr_hgpID.per_km_en_per_person_costs_per_transport_type,
    zip_code_Recr_hgpID.fuel_cost_total
    FROM zip_code_Recr_hgpID
    ORDER BY zip_code_Recr_hgpID.hgpID,
    zip_code_Recr_hgpID.RecrID,
    zip_code_Recr_hgpID.zip_code,
    zip_code_Recr_hgpID.transport_type_ID,
    zip_code_Recr_hgpID.household_types,
    zip_code_Recr_hgpID.group_types;"""

QUERIES["zip_code_Recr_hgpID_transport_activities_costs"] = """SELECT hgpID_Recr_activities_costs.hgpID,
    hgpID_Recr_activities_costs.RecrID,
    zip_code_Recr_hgpID_transport_costs.zip_code,
    hgpID_Recr_activities_costs.activity_pattern,
    zip_code_Recr_hgpID_transport_costs.transport_type_ID,
    hgpID_Recr_activities_costs.Time_segment,
    zip_code_Recr_hgpID_transport_costs.transport_type_definition,
    hgpID_Recr_activities_costs.activity_pattern_definition,
    zip_code_Recr_hgpID_transport_costs.household_types,
    zip_code_Recr_hgpID_transport_costs.household_types_definition,
    zip_code_Recr_hgpID_transport_costs.group_types,
    zip_code_Recr_hgpID_transport_costs.group_types_definition,
    hgpID_Recr_activities_costs.recreation_areas,
    hgpID_Recr_activities_costs.type_of_recreation_areas,
    hgpID_Recr_activities_costs.type_of_recreation_areas_definition,
    hgpID_Recr_activities_costs.period,
    hgpID_Recr_activities_costs.minimum_number_of_times_per_activity,
    hgpID_Recr_activities_costs.maximum_number_of_times_per_activity,
    hgpID_Recr_activities_costs.to_spend_minimum_time_per_activity,
    hgpID_Recr_activities_costs.to_spend_maximum_time_per_activity,
    hgpID_Recr_activities_costs.fixed_costs_per_activity,
    hgpID_Recr_activities_costs.costs_per_hour_per_activity,
    hgpID_Recr_activities_costs.costs_per_person_per_activity,
    hgpID_Recr_activities_costs.costs_per_hour_and_person_per_activity,
    hgpID_Recr_activities_costs.price_of_sights_or_park_per_adult,
    hgpID_Recr_activities_costs.price_of_sights_or_park_per_child,
    hgpID_Recr_activities_costs.price_of_sights_or_park_per_dog,
    hgpID_Recr_activities_costs.price_of_parking,
        CASE
        WHEN zip_code_Recr_hgpID_transport_costs.transport_type_ID = 1
OR zip_code_Recr_hgpID_transport_costs.transport_type_ID = 2 THEN 0 ELSE  hgpID_Recr_activities_costs.price_of_parking END AS price_of_parking_transport,
    zip_code_Recr_hgpID_transport_costs.transport_travel_time_sec,
    zip_code_Recr_hgpID_transport_costs.transport_speed_km_per_hour,
    zip_code_Recr_hgpID_transport_costs.Year,
    zip_code_Recr_hgpID_transport_costs.household_types_budget_per_year,
    zip_code_Recr_hgpID_transport_costs.maximum_budget_per_day,
    zip_code_Recr_hgpID_transport_costs.maximum_budget_per_year,
    zip_code_Recr_hgpID_transport_costs.number_of_adults,
    zip_code_Recr_hgpID_transport_costs.number_of_children,
    zip_code_Recr_hgpID_transport_costs.number_of_groups,
    zip_code_Recr_hgpID_transport_costs.number_of_persons,
    zip_code_Recr_hgpID_transport_costs.maximum_of_total_time,
    zip_code_Recr_hgpID_transport_costs.wait_time_per_full_travel,
    zip_code_Recr_hgpID_transport_costs.minimum_distance_used,
    zip_code_Recr_hgpID_transport_costs.maximum_distance_used,
    zip_code_Recr_hgpID_transport_costs.fixed_costs_per_transport_type,
    zip_code_Recr_hgpID_transport_costs.per_km_costs_per_transport_type,
    zip_code_Recr_hgpID_transport_costs.per_person_costs_per_transport_type,
    zip_code_Recr_hgpID_transport_costs.per_km_en_per_person_costs_per_transport_type,
    zip_code_Recr_hgpID_transport_costs.fuel_cost_total,
    hgpID_Recr_activities_costs.number_available_per_time_segment,
    hgpID_Recr_activities_costs.Time_available_per_time_segment
FROM hgpID_Recr_activities_costs
INNER JOIN zip_code_Recr_hgpID_transport_costs ON (hgpID_Recr_activities_costs.RecrID = zip_code_Recr_hgpID_transport_costs.RecrID) AND (hgpID_Recr_activities_costs.hgpID = zip_code_Recr_hgpID_transport_costs.hgpID)
    GROUP BY hgpID_Recr_activities_costs.hgpID,
    hgpID_Recr_activities_costs.RecrID,
    zip_code_Recr_hgpID_transport_costs.zip_code,
    hgpID_Recr_activities_costs.activity_pattern,
    zip_code_Recr_hgpID_transport_costs.transport_type_ID,
    hgpID_Recr_activities_costs.Time_segment,
    zip_code_Recr_hgpID_transport_costs.transport_type_definition,
    hgpID_Recr_activities_costs.activity_pattern_definition,
    zip_code_Recr_hgpID_transport_costs.household_types,
    zip_code_Recr_hgpID_transport_costs.household_types_definition,
    zip_code_Recr_hgpID_transport_costs.group_types,
    zip_code_Recr_hgpID_transport_costs.group_types_definition,
    hgpID_Recr_activities_costs.recreation_areas,
    hgpID_Recr_activities_costs.type_of_recreation_areas,
    hgpID_Recr_activities_costs.type_of_recreation_areas_definition,
    hgpID_Recr_activities_costs.period,
    hgpID_Recr_activities_costs.minimum_number_of_times_per_activity,
    hgpID_Recr_activities_costs.maximum_number_of_times_per_activity,
    hgpID_Recr_activities_costs.to_spend_minimum_time_per_activity,
    hgpID_Recr_activities_costs.to_spend_maximum_time_per_activity,
    hgpID_Recr_activities_costs.fixed_costs_per_activity,
    hgpID_Recr_activities_costs.costs_per_hour_per_activity,
    hgpID_Recr_activities_costs.costs_per_person_per_activity,
    hgpID_Recr_activities_costs.costs_per_hour_and_person_per_activity,
    hgpID_Recr_activities_costs.price_of_sights_or_park_per_adult,
    hgpID_Recr_activities_costs.price_of_sights_or_park_per_child,
    hgpID_Recr_activities_costs.price_of_sights_or_park_per_dog,
    hgpID_Recr_activities_costs.price_of_parking,
    zip_code_Recr_hgpID_transport_costs.distances_km,
    zip_code_Recr_hgpID_transport_costs.fuel_cost_total,
    zip_code_Recr_hgpID_transport_costs.transport_travel_time_sec,
    zip_code_Recr_hgpID_transport_costs.transport_speed_km_per_hour,
    zip_code_Recr_hgpID_transport_costs.Year,
    zip_code_Recr_hgpID_transport_costs.household_types_budget_per_year,
    zip_code_Recr_hgpID_transport_costs.maximum_budget_per_day,
    zip_code_Recr_hgpID_transport_costs.maximum_budget_per_year,
    zip_code_Recr_hgpID_transport_costs.number_of_adults,
    zip_code_Recr_hgpID_transport_costs.number_of_children,
    zip_code_Recr_hgpID_transport_costs.number_of_groups,
    zip_code_Recr_hgpID_transport_costs.number_of_persons,
    zip_code_Recr_hgpID_transport_costs.maximum_of_total_time,
    zip_code_Recr_hgpID_transport_costs.wait_time_per_full_travel,
    zip_code_Recr_hgpID_transport_costs.minimum_distance_used,
    zip_code_Recr_hgpID_transport_costs.maximum_distance_used,
    zip_code_Recr_hgpID_transport_costs.fixed_costs_per_transport_type,
    zip_code_Recr_hgpID_transport_costs.per_km_costs_per_transport_type,
    zip_code_Recr_hgpID_transport_costs.per_person_costs_per_transport_type,
    zip_code_Recr_hgpID_transport_costs.per_km_en_per_person_costs_per_transport_type,
    hgpID_Recr_activities_costs.number_available_per_time_segment,
    hgpID_Recr_activities_costs.Time_available_per_time_segment
    ORDER BY hgpID_Recr_activities_costs.hgpID,
    hgpID_Recr_activities_costs.RecrID,
    zip_code_Recr_hgpID_transport_costs.zip_code,
    hgpID_Recr_activities_costs.activity_pattern,
    zip_code_Recr_hgpID_transport_costs.transport_type_ID,
    hgpID_Recr_activities_costs.Time_segment;"""

QUERIES["z_c_R_hgpID_transport_activities_costs_A"] = """SELECT zip_code_Recr_hgpID_transport_costs.RecrID,
    zip_code_Recr_hgpID_transport_costs.hgpID,
	zip_code_Recr_hgpID_transport_costs.zip_code,
	zip_code_Recr_hgpID_transport_activities_costs.Time_segment,
	zip_code_Recr_hgpID_transport_costs.transport_type_ID,
	zip_code_Recr_hgpID_transport_activities_costs.activity_pattern,
	zip_code_Recr_hgpID_transport_activities_costs.activity_pattern_definition,
	zip_code_Recr_hgpID_transport_costs.transport_type_definition,
	zip_code_Recr_hgpID_transport_costs.household_types,
	zip_code_Recr_hgpID_transport_costs.household_types_definition,
	zip_code_Recr_hgpID_transport_costs.group_types,
	zip_code_Recr_hgpID_transport_costs.dog,
	zip_code_Recr_hgpID_transport_costs.group_types_definition,
	zip_code_Recr_hgpID_transport_activities_costs.recreation_areas,
	zip_code_Recr_hgpID_transport_costs.distances_km,
	zip_code_Recr_hgpID_transport_costs.fuel_cost_total,
	zip_code_Recr_hgpID_transport_costs.transport_travel_time_sec,
	zip_code_Recr_hgpID_transport_costs.transport_speed_km_per_hour,
	zip_code_Recr_hgpID_transport_costs.Year,
	zip_code_Recr_hgpID_transport_costs.household_types_budget_per_year,
	zip_code_Recr_hgpID_transport_costs.maximum_budget_per_day,
	zip_code_Recr_hgpID_transport_costs.maximum_budget_per_year,
	zip_code_Recr_hgpID_transport_costs.number_of_groups,
	zip_code_Recr_hgpID_transport_costs.number_of_persons,
	zip_code_Recr_hgpID_transport_costs.number_of_adults,
	zip_code_Recr_hgpID_transport_costs.number_of_children,
	zip_code_Recr_hgpID_transport_costs.maximum_of_total_time,
	zip_code_Recr_hgpID_transport_costs.wait_time_per_full_travel,
	zip_code_Recr_hgpID_transport_costs.minimum_distance_used,
	zip_code_Recr_hgpID_transport_costs.maximum_distance_used,
	zip_code_Recr_hgpID_transport_costs.fixed_costs_per_transport_type,
	zip_code_Recr_hgpID_transport_costs.per_km_costs_per_transport_type,
	zip_code_Recr_hgpID_transport_costs.per_person_costs_per_transport_type,
	zip_code_Recr_hgpID_transport_costs.per_km_en_per_person_costs_per_transport_type,
	zip_code_Recr_hgpID_transport_activities_costs.type_of_recreation_areas,
	zip_code_Recr_hgpID_transport_activities_costs.type_of_recreation_areas_definition,
	zip_code_Recr_hgpID_transport_activities_costs.period,
	zip_code_Recr_hgpID_transport_activities_costs.minimum_number_of_times_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs.maximum_number_of_times_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs.to_spend_minimum_time_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs.to_spend_maximum_time_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs.fixed_costs_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs.costs_per_hour_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs.costs_per_person_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs.costs_per_hour_and_person_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs.number_available_per_time_segment,
	zip_code_Recr_hgpID_transport_activities_costs.Time_available_per_time_segment,
	zip_code_Recr_hgpID_transport_activities_costs.price_of_sights_or_park_per_adult,
	zip_code_Recr_hgpID_transport_activities_costs.price_of_sights_or_park_per_child,
	zip_code_Recr_hgpID_transport_activities_costs.price_of_sights_or_park_per_dog,
	zip_code_Recr_hgpID_transport_activities_costs.price_of_parking,
	zip_code_Recr_hgpID_transport_activities_costs.price_of_parking_transport,
	(zip_code_Recr_hgpID_transport_activities_costs.price_of_sights_or_park_per_adult+
	zip_code_Recr_hgpID_transport_activities_costs.price_of_sights_or_park_per_child+
	zip_code_Recr_hgpID_transport_activities_costs.price_of_sights_or_park_per_dog+
	zip_code_Recr_hgpID_transport_activities_costs.price_of_parking_transport) AS activities_extra_costs
	FROM zip_code_Recr_hgpID_transport_costs
    INNER JOIN zip_code_Recr_hgpID_transport_activities_costs ON (zip_code_Recr_hgpID_transport_costs.transport_type_ID =
	zip_code_Recr_hgpID_transport_activities_costs.transport_type_ID) AND
	(zip_code_Recr_hgpID_transport_costs.RecrID = 	zip_code_Recr_hgpID_transport_activities_costs.RecrID)
	AND (zip_code_Recr_hgpID_transport_costs.hgpID =
	zip_code_Recr_hgpID_transport_activities_costs.hgpID) AND
	(zip_code_Recr_hgpID_transport_costs.zip_code =
	zip_code_Recr_hgpID_transport_activities_costs.zip_code)
    GROUP BY zip_code_Recr_hgpID_transport_costs.RecrID, 	zip_code_Recr_hgpID_transport_costs.hgpID,
	zip_code_Recr_hgpID_transport_costs.zip_code,
	zip_code_Recr_hgpID_transport_activities_costs.Time_segment,
	zip_code_Recr_hgpID_transport_costs.transport_type_ID,
	zip_code_Recr_hgpID_transport_activities_costs.activity_pattern,
	zip_code_Recr_hgpID_transport_activities_costs.activity_pattern_definition,
	zip_code_Recr_hgpID_transport_costs.transport_type_definition,
	zip_code_Recr_hgpID_transport_costs.household_types,
	zip_code_Recr_hgpID_transport_costs.household_types_definition,
	zip_code_Recr_hgpID_transport_costs.group_types,
	zip_code_Recr_hgpID_transport_costs.dog,
	zip_code_Recr_hgpID_transport_costs.group_types_definition,
	zip_code_Recr_hgpID_transport_activities_costs.recreation_areas,
	zip_code_Recr_hgpID_transport_costs.distances_km,
	zip_code_Recr_hgpID_transport_costs.fuel_cost_total,
	zip_code_Recr_hgpID_transport_costs.transport_travel_time_sec,
	zip_code_Recr_hgpID_transport_costs.transport_speed_km_per_hour,
	zip_code_Recr_hgpID_transport_costs.Year,
	zip_code_Recr_hgpID_transport_costs.household_types_budget_per_year,
	zip_code_Recr_hgpID_transport_costs.maximum_budget_per_day,
	zip_code_Recr_hgpID_transport_costs.maximum_budget_per_year,
	zip_code_Recr_hgpID_transport_costs.number_of_groups,
	zip_code_Recr_hgpID_transport_costs.number_of_persons,
	zip_code_Recr_hgpID_transport_costs.number_of_adults,
	zip_code_Recr_hgpID_transport_costs.number_of_children,
	zip_code_Recr_hgpID_transport_costs.maximum_of_total_time,
	zip_code_Recr_hgpID_transport_costs.wait_time_per_full_travel,
	zip_code_Recr_hgpID_transport_costs.minimum_distance_used,
	zip_code_Recr_hgpID_transport_costs.maximum_distance_used,
	zip_code_Recr_hgpID_transport_costs.fixed_costs_per_transport_type,
	zip_code_Recr_hgpID_transport_costs.per_km_costs_per_transport_type,
	zip_code_Recr_hgpID_transport_costs.per_person_costs_per_transport_type,
	zip_code_Recr_hgpID_transport_costs.per_km_en_per_person_costs_per_transport_type,
	zip_code_Recr_hgpID_transport_activities_costs.type_of_recreation_areas,
	zip_code_Recr_hgpID_transport_activities_costs.type_of_recreation_areas_definition,
	zip_code_Recr_hgpID_transport_activities_costs.period,
	zip_code_Recr_hgpID_transport_activities_costs.minimum_number_of_times_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs.maximum_number_of_times_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs.to_spend_minimum_time_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs.to_spend_maximum_time_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs.fixed_costs_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs.costs_per_hour_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs.costs_per_person_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs.costs_per_hour_and_person_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs.number_available_per_time_segment,
	zip_code_Recr_hgpID_transport_activities_costs.Time_available_per_time_segment,
	zip_code_Recr_hgpID_transport_activities_costs.price_of_sights_or_park_per_adult,
	zip_code_Recr_hgpID_transport_activities_costs.price_of_sights_or_park_per_child,
	zip_code_Recr_hgpID_transport_activities_costs.price_of_sights_or_park_per_dog,
	zip_code_Recr_hgpID_transport_activities_costs.price_of_parking,
	zip_code_Recr_hgpID_transport_activities_costs.price_of_parking_transport
    ORDER BY zip_code_Recr_hgpID_transport_activities_costs.RecrID,
     zip_code_Recr_hgpID_transport_activities_costs.hgpID,
     zip_code_Recr_hgpID_transport_activities_costs.zip_code,
     zip_code_Recr_hgpID_transport_activities_costs.transport_type_ID,
     zip_code_Recr_hgpID_transport_activities_costs.activity_pattern,
     zip_code_Recr_hgpID_transport_activities_costs.Time_segment;"""

QUERIES["zip_code_Recr_hgpID_transport_activities_costs_B"] = """SELECT
	z_c_R_hgpID_transport_activities_costs_A.hgpID,
	z_c_R_hgpID_transport_activities_costs_A.RecrID,
	z_c_R_hgpID_transport_activities_costs_A.zip_code,
	z_c_R_hgpID_transport_activities_costs_A.transport_type_ID,
	z_c_R_hgpID_transport_activities_costs_A.activity_pattern,
	z_c_R_hgpID_transport_activities_costs_A.Time_segment,
	z_c_R_hgpID_transport_activities_costs_A.transport_type_definition,
	z_c_R_hgpID_transport_activities_costs_A.activity_pattern_definition,
	z_c_R_hgpID_transport_activities_costs_A.household_types,
	z_c_R_hgpID_transport_activities_costs_A.household_types_definition,
	z_c_R_hgpID_transport_activities_costs_A.group_types,
	z_c_R_hgpID_transport_activities_costs_A.group_types_definition,
	z_c_R_hgpID_transport_activities_costs_A.recreation_areas,
	z_c_R_hgpID_transport_activities_costs_A.distances_km,
	z_c_R_hgpID_transport_activities_costs_A.transport_travel_time_sec,
	z_c_R_hgpID_transport_activities_costs_A.transport_speed_km_per_hour,
	z_c_R_hgpID_transport_activities_costs_A.Year,
	z_c_R_hgpID_transport_activities_costs_A.household_types_budget_per_year,
	z_c_R_hgpID_transport_activities_costs_A.maximum_budget_per_day,
	z_c_R_hgpID_transport_activities_costs_A.maximum_budget_per_year,
	z_c_R_hgpID_transport_activities_costs_A.number_of_groups,
	z_c_R_hgpID_transport_activities_costs_A.number_of_persons,
	z_c_R_hgpID_transport_activities_costs_A.number_of_adults,
	z_c_R_hgpID_transport_activities_costs_A.number_of_children,
	z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time,
	z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel,
	z_c_R_hgpID_transport_activities_costs_A.minimum_distance_used,
	z_c_R_hgpID_transport_activities_costs_A.maximum_distance_used,
	z_c_R_hgpID_transport_activities_costs_A.fixed_costs_per_transport_type,
	z_c_R_hgpID_transport_activities_costs_A.per_km_costs_per_transport_type,
	z_c_R_hgpID_transport_activities_costs_A.per_person_costs_per_transport_type,
	z_c_R_hgpID_transport_activities_costs_A.per_km_en_per_person_costs_per_transport_type,
	z_c_R_hgpID_transport_activities_costs_A.type_of_recreation_areas,
	z_c_R_hgpID_transport_activities_costs_A.type_of_recreation_areas_definition,
	z_c_R_hgpID_transport_activities_costs_A.period,
	z_c_R_hgpID_transport_activities_costs_A.minimum_number_of_times_per_activity,
	z_c_R_hgpID_transport_activities_costs_A.maximum_number_of_times_per_activity,
	z_c_R_hgpID_transport_activities_costs_A.to_spend_minimum_time_per_activity,
	z_c_R_hgpID_transport_activities_costs_A.to_spend_maximum_time_per_activity,
	z_c_R_hgpID_transport_activities_costs_A.fixed_costs_per_activity,
	z_c_R_hgpID_transport_activities_costs_A.costs_per_hour_per_activity,
	z_c_R_hgpID_transport_activities_costs_A.costs_per_person_per_activity,
	z_c_R_hgpID_transport_activities_costs_A.costs_per_hour_and_person_per_activity,
	z_c_R_hgpID_transport_activities_costs_A.number_available_per_time_segment,
	z_c_R_hgpID_transport_activities_costs_A.Time_available_per_time_segment,
	z_c_R_hgpID_transport_activities_costs_A.price_of_sights_or_park_per_adult,
	z_c_R_hgpID_transport_activities_costs_A.price_of_sights_or_park_per_child,
	z_c_R_hgpID_transport_activities_costs_A.price_of_parking,
       z_c_R_hgpID_transport_activities_costs_A.activities_extra_costs,
	z_c_R_hgpID_transport_activities_costs_A.fuel_cost_total,
  (z_c_R_hgpID_transport_activities_costs_A.transport_travel_time_sec)/60 AS transport_travel_time_min,
  (z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel + (z_c_R_hgpID_transport_activities_costs_A. transport_travel_time_sec)/60) AS transport_travel_time_total,
2*(z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel+z_c_R_hgpID_transport_activities_costs_A.transport_travel_time_sec/60)*(100-z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time)/z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time AS percent,
    (CASE
WHEN (z_c_R_hgpID_transport_activities_costs_A.minimum_number_of_times_per_activity >= (2*(z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel + (z_c_R_hgpID_transport_activities_costs_A.transport_travel_time_sec)/60)) * ((100-z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time)/z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time)) THEN z_c_R_hgpID_transport_activities_costs_A.to_spend_minimum_time_per_activity ELSE ((2*(z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel + (z_c_R_hgpID_transport_activities_costs_A.transport_travel_time_sec)/60)) * ((100-z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time)/z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time)) END) AS maxduration,
    (2 * (z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel + (z_c_R_hgpID_transport_activities_costs_A. transport_travel_time_sec)/60)) +
    (CASE
    WHEN
    (2*(z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel + (z_c_R_hgpID_transport_activities_costs_A. transport_travel_time_sec)/60)+ 	z_c_R_hgpID_transport_activities_costs_A.to_spend_minimum_time_per_activity>=2*(z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel+
z_c_R_hgpID_transport_activities_costs_A.transport_travel_time_sec/60)*(100-z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time)/z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time) THEN
    z_c_R_hgpID_transport_activities_costs_A.to_spend_minimum_time_per_activity ELSE 2*(z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel+
z_c_R_hgpID_transport_activities_costs_A.transport_travel_time_sec/60)*(100-z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time)/z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time END) AS mintime,
   (z_c_R_hgpID_transport_activities_costs_A.per_km_costs_per_transport_type +
	(z_c_R_hgpID_transport_activities_costs_A.number_of_persons * z_c_R_hgpID_transport_activities_costs_A.per_km_en_per_person_costs_per_transport_type)) AS variable_costs,
z_c_R_hgpID_transport_activities_costs_A.fixed_costs_per_transport_type +
z_c_R_hgpID_transport_activities_costs_A.per_person_costs_per_transport_type AS private_costs_per_transport_type,
2*((z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel + (z_c_R_hgpID_transport_activities_costs_A. transport_travel_time_sec)/60))*
(z_c_R_hgpID_transport_activities_costs_A.per_km_costs_per_transport_type+
(z_c_R_hgpID_transport_activities_costs_A.number_of_persons*
z_c_R_hgpID_transport_activities_costs_A.per_km_costs_per_transport_type))+
z_c_R_hgpID_transport_activities_costs_A.fixed_costs_per_transport_type+
z_c_R_hgpID_transport_activities_costs_A.per_person_costs_per_transport_type AS travel_costs,
z_c_R_hgpID_transport_activities_costs_A.fixed_costs_per_activity +
z_c_R_hgpID_transport_activities_costs_A.activities_extra_costs+
(z_c_R_hgpID_transport_activities_costs_A.number_of_persons*
z_c_R_hgpID_transport_activities_costs_A.costs_per_person_per_activity) AS activities_costs,
z_c_R_hgpID_transport_activities_costs_A.costs_per_hour_per_activity +
(z_c_R_hgpID_transport_activities_costs_A.number_of_persons*
z_c_R_hgpID_transport_activities_costs_A.costs_per_hour_and_person_per_activity) AS activities_costs_per_hour,
z_c_R_hgpID_transport_activities_costs_A.fixed_costs_per_activity+
z_c_R_hgpID_transport_activities_costs_A.activities_extra_costs+
(z_c_R_hgpID_transport_activities_costs_A.number_of_persons*
z_c_R_hgpID_transport_activities_costs_A.costs_per_person_per_activity)+
2*((z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel + (z_c_R_hgpID_transport_activities_costs_A. transport_travel_time_sec)/60))*
(z_c_R_hgpID_transport_activities_costs_A.per_km_costs_per_transport_type+
(z_c_R_hgpID_transport_activities_costs_A.number_of_persons*
z_c_R_hgpID_transport_activities_costs_A.per_km_costs_per_transport_type))+
z_c_R_hgpID_transport_activities_costs_A.fixed_costs_per_transport_type+
z_c_R_hgpID_transport_activities_costs_A.per_person_costs_per_transport_type AS fixed_costs,
((2 * (z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel + (z_c_R_hgpID_transport_activities_costs_A. transport_travel_time_sec)/60)) +
    (CASE
    WHEN
    (2*(z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel + (z_c_R_hgpID_transport_activities_costs_A. transport_travel_time_sec)/60)+ 	z_c_R_hgpID_transport_activities_costs_A.to_spend_minimum_time_per_activity>=2*(z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel+
z_c_R_hgpID_transport_activities_costs_A.transport_travel_time_sec/60)*(100-z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time)/z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time) THEN
    z_c_R_hgpID_transport_activities_costs_A.to_spend_minimum_time_per_activity ELSE 2*(z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel+
z_c_R_hgpID_transport_activities_costs_A.transport_travel_time_sec/60)*(100-z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time)/z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time END)) *
(z_c_R_hgpID_transport_activities_costs_A.costs_per_hour_per_activity +
(z_c_R_hgpID_transport_activities_costs_A.number_of_persons*
z_c_R_hgpID_transport_activities_costs_A.costs_per_hour_and_person_per_activity)) AS minute_time_costs,
z_c_R_hgpID_transport_activities_costs_A.fixed_costs_per_activity+
z_c_R_hgpID_transport_activities_costs_A.activities_extra_costs+
(z_c_R_hgpID_transport_activities_costs_A.number_of_persons*
z_c_R_hgpID_transport_activities_costs_A.costs_per_person_per_activity)+
2*((z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel + (z_c_R_hgpID_transport_activities_costs_A. transport_travel_time_sec)/60))*
(z_c_R_hgpID_transport_activities_costs_A.per_km_costs_per_transport_type+
(z_c_R_hgpID_transport_activities_costs_A.number_of_persons*
z_c_R_hgpID_transport_activities_costs_A.per_km_costs_per_transport_type))+
z_c_R_hgpID_transport_activities_costs_A.fixed_costs_per_transport_type+
z_c_R_hgpID_transport_activities_costs_A.per_person_costs_per_transport_type +
((2 * (z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel + (z_c_R_hgpID_transport_activities_costs_A. transport_travel_time_sec)/60)) +
    (CASE
    WHEN
    (2*(z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel + (z_c_R_hgpID_transport_activities_costs_A. transport_travel_time_sec)/60)+ 	z_c_R_hgpID_transport_activities_costs_A.to_spend_minimum_time_per_activity>=2*(z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel+
z_c_R_hgpID_transport_activities_costs_A.transport_travel_time_sec/60)*(100-z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time)/z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time) THEN
    z_c_R_hgpID_transport_activities_costs_A.to_spend_minimum_time_per_activity ELSE 2*(z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel+
z_c_R_hgpID_transport_activities_costs_A.transport_travel_time_sec/60)*(100-z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time)/z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time END)) *
(z_c_R_hgpID_transport_activities_costs_A.costs_per_hour_per_activity +
(z_c_R_hgpID_transport_activities_costs_A.number_of_persons*
z_c_R_hgpID_transport_activities_costs_A.costs_per_hour_and_person_per_activity)) AS total_activities_costs,
z_c_R_hgpID_transport_activities_costs_A.maximum_budget_per_day -
(z_c_R_hgpID_transport_activities_costs_A.fixed_costs_per_activity+
z_c_R_hgpID_transport_activities_costs_A.activities_extra_costs+
(z_c_R_hgpID_transport_activities_costs_A.number_of_persons*
z_c_R_hgpID_transport_activities_costs_A.costs_per_person_per_activity)+
2*((z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel + (z_c_R_hgpID_transport_activities_costs_A. transport_travel_time_sec)/60))*
(z_c_R_hgpID_transport_activities_costs_A.per_km_costs_per_transport_type+
(z_c_R_hgpID_transport_activities_costs_A.number_of_persons*
z_c_R_hgpID_transport_activities_costs_A.per_km_costs_per_transport_type))+
z_c_R_hgpID_transport_activities_costs_A.fixed_costs_per_transport_type+
z_c_R_hgpID_transport_activities_costs_A.per_person_costs_per_transport_type +
((2 * (z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel + (z_c_R_hgpID_transport_activities_costs_A. transport_travel_time_sec)/60)) +
    (CASE
    WHEN
    (2*(z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel + (z_c_R_hgpID_transport_activities_costs_A. transport_travel_time_sec)/60)+ 	z_c_R_hgpID_transport_activities_costs_A.to_spend_minimum_time_per_activity>=2*(z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel+
z_c_R_hgpID_transport_activities_costs_A.transport_travel_time_sec/60)*(100-z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time)/z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time) THEN
    z_c_R_hgpID_transport_activities_costs_A.to_spend_minimum_time_per_activity ELSE 2*(z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel+
z_c_R_hgpID_transport_activities_costs_A.transport_travel_time_sec/60)*(100-z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time)/z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time END)) *
(z_c_R_hgpID_transport_activities_costs_A.costs_per_hour_per_activity +
(z_c_R_hgpID_transport_activities_costs_A.number_of_persons*
z_c_R_hgpID_transport_activities_costs_A.costs_per_hour_and_person_per_activity))) AS difference_in_costs
FROM
	z_c_R_hgpID_transport_activities_costs_A
GROUP BY
	z_c_R_hgpID_transport_activities_costs_A.hgpID,
	z_c_R_hgpID_transport_activities_costs_A.RecrID,
	z_c_R_hgpID_transport_activities_costs_A.zip_code,
	z_c_R_hgpID_transport_activities_costs_A.transport_type_ID,
	z_c_R_hgpID_transport_activities_costs_A.activity_pattern,
	z_c_R_hgpID_transport_activities_costs_A.Time_segment,
	z_c_R_hgpID_transport_activities_costs_A.transport_type_definition,
	z_c_R_hgpID_transport_activities_costs_A.activity_pattern_definition,
	z_c_R_hgpID_transport_activities_costs_A.household_types,
	z_c_R_hgpID_transport_activities_costs_A.household_types_definition,
	z_c_R_hgpID_transport_activities_costs_A.group_types,
	z_c_R_hgpID_transport_activities_costs_A.group_types_definition,
	z_c_R_hgpID_transport_activities_costs_A.recreation_areas,
	z_c_R_hgpID_transport_activities_costs_A.distances_km,
	z_c_R_hgpID_transport_activities_costs_A.transport_travel_time_sec,
	z_c_R_hgpID_transport_activities_costs_A.transport_speed_km_per_hour,
	z_c_R_hgpID_transport_activities_costs_A.Year,
	z_c_R_hgpID_transport_activities_costs_A.household_types_budget_per_year,
	z_c_R_hgpID_transport_activities_costs_A.maximum_budget_per_day,
	z_c_R_hgpID_transport_activities_costs_A.maximum_budget_per_year,
	z_c_R_hgpID_transport_activities_costs_A.number_of_groups,
	z_c_R_hgpID_transport_activities_costs_A.number_of_persons,
	z_c_R_hgpID_transport_activities_costs_A.number_of_adults,
	z_c_R_hgpID_transport_activities_costs_A.number_of_children,
	z_c_R_hgpID_transport_activities_costs_A.maximum_of_total_time,
	z_c_R_hgpID_transport_activities_costs_A.wait_time_per_full_travel,
	z_c_R_hgpID_transport_activities_costs_A.minimum_distance_used,
	z_c_R_hgpID_transport_activities_costs_A.maximum_distance_used,
	z_c_R_hgpID_transport_activities_costs_A.fixed_costs_per_transport_type,
	z_c_R_hgpID_transport_activities_costs_A.per_km_costs_per_transport_type,
	z_c_R_hgpID_transport_activities_costs_A.per_person_costs_per_transport_type,
	z_c_R_hgpID_transport_activities_costs_A.per_km_en_per_person_costs_per_transport_type,
	z_c_R_hgpID_transport_activities_costs_A.type_of_recreation_areas,
	z_c_R_hgpID_transport_activities_costs_A.type_of_recreation_areas_definition,
	z_c_R_hgpID_transport_activities_costs_A.period,
	z_c_R_hgpID_transport_activities_costs_A.minimum_number_of_times_per_activity,
	z_c_R_hgpID_transport_activities_costs_A.maximum_number_of_times_per_activity,
	z_c_R_hgpID_transport_activities_costs_A.to_spend_minimum_time_per_activity,
	z_c_R_hgpID_transport_activities_costs_A.to_spend_maximum_time_per_activity,
	z_c_R_hgpID_transport_activities_costs_A.fixed_costs_per_activity,
	z_c_R_hgpID_transport_activities_costs_A.costs_per_hour_per_activity,
	z_c_R_hgpID_transport_activities_costs_A.costs_per_person_per_activity,
	z_c_R_hgpID_transport_activities_costs_A.costs_per_hour_and_person_per_activity,
	z_c_R_hgpID_transport_activities_costs_A.number_available_per_time_segment,
	z_c_R_hgpID_transport_activities_costs_A.Time_available_per_time_segment,
	z_c_R_hgpID_transport_activities_costs_A.price_of_sights_or_park_per_adult,
	z_c_R_hgpID_transport_activities_costs_A.price_of_sights_or_park_per_child,
	z_c_R_hgpID_transport_activities_costs_A.price_of_parking,
	z_c_R_hgpID_transport_activities_costs_A.fuel_cost_total,
	z_c_R_hgpID_transport_activities_costs_A.activities_extra_costs
ORDER BY
	z_c_R_hgpID_transport_activities_costs_A.hgpID,
	z_c_R_hgpID_transport_activities_costs_A.RecrID,
	z_c_R_hgpID_transport_activities_costs_A.zip_code,
	z_c_R_hgpID_transport_activities_costs_A.transport_type_ID,
	z_c_R_hgpID_transport_activities_costs_A.activity_pattern,
	z_c_R_hgpID_transport_activities_costs_A.Time_segment,
	z_c_R_hgpID_transport_activities_costs_A.household_types,
	z_c_R_hgpID_transport_activities_costs_A.group_types;"""

QUERIES["Final_table"] = """SELECT 	zip_code_Recr_hgpID_transport_activities_costs_B.hgpID,
	zip_code_Recr_hgpID_transport_activities_costs_B.RecrID,
	zip_code_Recr_hgpID_transport_activities_costs_B.zip_code,
	zip_code_Recr_hgpID_transport_activities_costs_B.transport_type_ID,
	zip_code_Recr_hgpID_transport_activities_costs_B.activity_pattern,
	zip_code_Recr_hgpID_transport_activities_costs_B.Time_segment,
	zip_code_Recr_hgpID_transport_activities_costs_B.transport_type_definition,
	zip_code_Recr_hgpID_transport_activities_costs_B.activity_pattern_definition,
	zip_code_Recr_hgpID_transport_activities_costs_B.household_types,
	zip_code_Recr_hgpID_transport_activities_costs_B.household_types_definition,
	zip_code_Recr_hgpID_transport_activities_costs_B.group_types,
	zip_code_Recr_hgpID_transport_activities_costs_B.group_types_definition,
	zip_code_Recr_hgpID_transport_activities_costs_B.recreation_areas,
	zip_code_Recr_hgpID_transport_activities_costs_B.distances_km,
	zip_code_Recr_hgpID_transport_activities_costs_B.transport_travel_time_sec,
	zip_code_Recr_hgpID_transport_activities_costs_B.transport_speed_km_per_hour,
	zip_code_Recr_hgpID_transport_activities_costs_B.Year,
	zip_code_Recr_hgpID_transport_activities_costs_B.maximum_budget_per_day,
	zip_code_Recr_hgpID_transport_activities_costs_B.maximum_budget_per_year,
	zip_code_Recr_hgpID_transport_activities_costs_B.number_of_groups,
	zip_code_Recr_hgpID_transport_activities_costs_B.number_of_children,
	zip_code_Recr_hgpID_transport_activities_costs_B.number_of_adults,
	zip_code_Recr_hgpID_transport_activities_costs_B.number_of_persons,
	zip_code_Recr_hgpID_transport_activities_costs_B.maximum_of_total_time,
	zip_code_Recr_hgpID_transport_activities_costs_B.wait_time_per_full_travel,
	zip_code_Recr_hgpID_transport_activities_costs_B.minimum_distance_used,
	zip_code_Recr_hgpID_transport_activities_costs_B.maximum_distance_used,
	zip_code_Recr_hgpID_transport_activities_costs_B.fixed_costs_per_transport_type,
	zip_code_Recr_hgpID_transport_activities_costs_B.per_km_costs_per_transport_type,
	zip_code_Recr_hgpID_transport_activities_costs_B.per_person_costs_per_transport_type,
	zip_code_Recr_hgpID_transport_activities_costs_B.per_km_en_per_person_costs_per_transport_type,
	zip_code_Recr_hgpID_transport_activities_costs_B.type_of_recreation_areas,
	zip_code_Recr_hgpID_transport_activities_costs_B.type_of_recreation_areas_definition,
	zip_code_Recr_hgpID_transport_activities_costs_B.period,
	zip_code_Recr_hgpID_transport_activities_costs_B.minimum_number_of_times_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs_B.maximum_number_of_times_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs_B.to_spend_minimum_time_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs_B.to_spend_maximum_time_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs_B.fixed_costs_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs_B.costs_per_hour_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs_B.costs_per_person_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs_B.costs_per_hour_and_person_per_activity,
	zip_code_Recr_hgpID_transport_activities_costs_B.number_available_per_time_segment,
	zip_code_Recr_hgpID_transport_activities_costs_B.Time_available_per_time_segment,
	zip_code_Recr_hgpID_transport_activities_costs_B.price_of_sights_or_park_per_adult,
	zip_code_Recr_hgpID_transport_activities_costs_B.price_of_sights_or_park_per_child,
	zip_code_Recr_hgpID_transport_activities_costs_B.price_of_parking,
	zip_code_Recr_hgpID_transport_activities_costs_B.activities_extra_costs,
	zip_code_Recr_hgpID_transport_activities_costs_B.transport_travel_time_min,
	zip_code_Recr_hgpID_transport_activities_costs_B.transport_travel_time_total,
	zip_code_Recr_hgpID_transport_activities_costs_B.percent,
	zip_code_Recr_hgpID_transport_activities_costs_B.maxduration,
	zip_code_Recr_hgpID_transport_activities_costs_B.mintime,
	zip_code_Recr_hgpID_transport_activities_costs_B.variable_costs,
	zip_code_Recr_hgpID_transport_activities_costs_B.private_costs_per_transport_type,
	zip_code_Recr_hgpID_transport_activities_costs_B.travel_costs,
	zip_code_Recr_hgpID_transport_activities_costs_B.activities_costs,
	zip_code_Recr_hgpID_transport_activities_costs_B.activities_costs_per_hour,
	zip_code_Recr_hgpID_transport_activities_costs_B.fixed_costs,
	zip_code_Recr_hgpID_transport_activities_costs_B.minute_time_costs,
	zip_code_Recr_hgpID_transport_activities_costs_B.total_activities_costs,
	zip_code_Recr_hgpID_transport_activities_costs_B.fuel_cost_total
FROM
	zip_code_Recr_hgpID_transport_activities_costs_B
ORDER BY
	zip_code_Recr_hgpID_transport_activities_costs_B.hgpID,
	zip_code_Recr_hgpID_transport_activities_costs_B.RecrID,
	zip_code_Recr_hgpID_transport_activities_costs_B.zip_code,
	zip_code_Recr_hgpID_transport_activities_costs_B.transport_type_ID,
	zip_code_Recr_hgpID_transport_activities_costs_B.activity_pattern,
	zip_code_Recr_hgpID_transport_activities_costs_B.Time_segment,
	zip_code_Recr_hgpID_transport_activities_costs_B.household_types,
	zip_code_Recr_hgpID_transport_activities_costs_B.group_types;"""

QUERIES["data"] = """SELECT Final_table.RecrID, Final_table.activity_pattern, Final_table.transport_type_ID, Final_table.Time_segment
    FROM Final_table
    GROUP BY Final_table.RecrID, Final_table.activity_pattern, Final_table.transport_type_ID, Final_table.Time_segment
    ORDER BY Final_table.RecrID, Final_table.activity_pattern, Final_table.transport_type_ID, Final_table.Time_segment;"""

QUERIES["ActInfo"] = """SELECT Final_table.activity_pattern,
    Avg(Final_table.maximum_number_of_times_per_activity) AS maximum_number_of_times_per_activity
    FROM Final_table
    GROUP BY Final_table.activity_pattern
    ORDER BY Final_table.activity_pattern, Avg(Final_table.maximum_number_of_times_per_activity);"""

QUERIES["TimeInfo"] = """SELECT Final_table.Time_segment,
    Avg(Final_table.number_available_per_time_segment) AS AvgOfnumber_available_per_time_segment
    FROM Final_table
    GROUP BY Final_table.Time_segment;"""

