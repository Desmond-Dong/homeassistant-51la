# 51.la Analytics Integration for Home Assistant

This integration allows you to monitor your 51.la website analytics in Home Assistant.

## Features

- Monitor today's UV, PV, new users, bounce rate, and average visit duration
- Track monthly and total statistics
- View historical highest statistics
- Automatic data refresh every 30 minutes
- Support for both low and high security authentication

## Installation

1. Copy the `51la` folder to your Home Assistant `custom_components` directory
2. Restart Home Assistant
3. Go to **Settings** > **Devices & Services** > **Add Integration**
4. Search for "51.la Analytics"
5. Enter your configuration details

## Configuration

You'll need the following information from your 51.la account:

- **Mask ID**: Your application statistics mask ID
- **Access Key**: Your user identification code / public verification parameter
- **Base URL**: Default is `https://v6-open.51.la` (usually doesn't need to be changed)
- **Use Secure Sign**: Enable for medium or high security authentication

### Finding Your Credentials

1. Log in to your 51.la dashboard
2. Navigate to your website/application statistics
3. Find your Mask ID and Access Key in the API settings

## Sensors

The integration provides the following sensors:

- **Today UV**: Today's unique visitors
- **Today PV**: Today's page views
- **Today New Users**: Today's new visitors
- **Today Bounce Rate**: Today's bounce rate (percentage)
- **Today Avg Duration**: Today's average visit duration (seconds)
- **Month UV**: Current month's unique visitors
- **Month PV**: Current month's page views
- **Total UV**: Total unique visitors
- **Total PV**: Total page views
- **Top UV**: Historical highest unique visitors
- **Top PV**: Historical highest page views



## Troubleshooting

### Authentication Issues

- Ensure your Mask ID and Access Key are correct
- For high security mode, make sure your signature generation is properly configured
- Check if your API access is enabled in 51.la settings

### No Data Showing

- Verify your 51.la account has data
- Check Home Assistant logs for API errors
- Ensure internet connectivity to the 51.la API
- Try manually refreshing the data using the service

### Integration Not Loading

- Check that all files are in the correct directory structure
- Restart Home Assistant after installation
- Verify no syntax errors in the Python files

## Requirements

- Home Assistant 2023.1 or newer
- `aiohttp` Python package (usually included with Home Assistant)
- Valid 51.la account with API access

## License

MIT License