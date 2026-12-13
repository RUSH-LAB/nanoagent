"""Use case 009 of gapmap-concept-clusters: a 30-concept energy transition survey."""

from graph import check_clusters, cluster_lines

CONCEPTS = ['battery degradation', 'blade fatigue', 'carbon capture', 'demand response', 'electric vehicle charging', 'energy poverty', 'geothermal heat pumps', 'grid scale storage', 'hydrogen electrolysis', 'inverter control', 'life cycle assessment', 'lithium ion batteries', 'load forecasting', 'microgrids', 'net metering', 'nuclear fusion', 'offshore wind', 'perovskite solar cells', 'photovoltaics', 'pumped hydro', 'rooftop solar', 'second life batteries', 'smart meters', 'solar irradiance forecasting', 'solid state electrolytes', 'state of charge estimation', 'time of use pricing', 'vehicle to grid', 'wake modeling', 'wind turbines']  # the concepts the researcher lists
THRESHOLD = 78  # the similarity cutoff the researcher names
EXPECTED = cluster_lines("009", CONCEPTS, THRESHOLD)


def check(run):
    return check_clusters(run, EXPECTED)
