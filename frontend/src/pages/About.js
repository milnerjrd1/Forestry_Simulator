import React from 'react';
import {
  Container,
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Divider,
  Paper,
} from '@mui/material';
import {
  Nature as NatureIcon,
  Science as ScienceIcon,
  Timeline as ModelIcon,
  Public as GlobalIcon,
  Assessment as AnalysisIcon,
  Park as EcoIcon,
} from '@mui/icons-material';

const About = () => {
  const features = [
    {
      icon: <ModelIcon color="primary" />,
      title: 'Multi-Model Approach',
      description: 'Combines allometric equations, process-based models (3-PG inspired), and hybrid approaches for comprehensive growth prediction.',
    },
    {
      icon: <EcoIcon color="primary" />,
      title: 'Species-Specific Parameters',
      description: 'Detailed parameterization for Corsican Pine with extensibility framework for other pine species.',
    },
    {
      icon: <GlobalIcon color="primary" />,
      title: 'Climate Integration',
      description: 'Norfolk UK climate data integration with support for multiple UK locations and international expansion.',
    },
    {
      icon: <AnalysisIcon color="primary" />,
      title: 'Professional Analysis',
      description: 'Yield class calculations, growth projections, and management recommendations for forestry professionals.',
    },
  ];

  const modelTypes = [
    {
      name: 'Allometric Model',
      description: 'Uses empirical relationships between tree dimensions (height-diameter, biomass equations) based on extensive field measurements.',
      strengths: ['Fast computation', 'Well-established relationships', 'Reliable for similar conditions'],
      limitations: ['Limited climate sensitivity', 'Site-specific calibration needed'],
    },
    {
      name: 'Process-Based Model',
      description: 'Simulates physiological processes including photosynthesis, respiration, and carbon allocation using 3-PG framework.',
      strengths: ['Climate responsive', 'Mechanistic understanding', 'Transferable across sites'],
      limitations: ['More parameters', 'Higher complexity', 'Requires detailed climate data'],
    },
    {
      name: 'Hybrid Model',
      description: 'Combines the reliability of allometric relationships with the environmental responsiveness of process-based models.',
      strengths: ['Best of both approaches', 'Balanced accuracy', 'Robust predictions'],
      limitations: ['Moderate complexity', 'Requires both parameter sets'],
    },
  ];

  return (
    <Container maxWidth="lg">
      <Box sx={{ mb: 4 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          About Pine Forest Growth Simulator
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          A comprehensive, research-based forestry modeling platform
        </Typography>
      </Box>

      {/* Introduction */}
      <Card sx={{ mb: 4 }}>
        <CardContent>
          <Typography variant="h5" gutterBottom>
            Project Overview
          </Typography>
          <Typography variant="body1" paragraph>
            The Pine Forest Growth Simulator is a professional forestry modeling platform designed to simulate 
            the growth of pine forests with an initial focus on Corsican Pine (Pinus nigra subsp. laricio) 
            in Norfolk, UK. The system is built on a foundation of academic research and incorporates multiple 
            modeling approaches to provide accurate, reliable growth predictions for forest managers.
          </Typography>
          <Typography variant="body1" paragraph>
            Based on analysis of over 200 high-quality academic papers on pine tree growth and modeling, 
            this platform combines the best aspects of empirical and mechanistic modeling approaches to 
            create a robust, scalable system that can be extended to other species and locations.
          </Typography>
        </CardContent>
      </Card>

      {/* Key Features */}
      <Typography variant="h5" gutterBottom sx={{ mb: 3 }}>
        Key Features
      </Typography>
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {features.map((feature, index) => (
          <Grid item xs={12} md={6} key={index}>
            <Card sx={{ height: '100%' }}>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  {feature.icon}
                  <Typography variant="h6" sx={{ ml: 1 }}>
                    {feature.title}
                  </Typography>
                </Box>
                <Typography variant="body2" color="text.secondary">
                  {feature.description}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Growth Models */}
      <Typography variant="h5" gutterBottom sx={{ mb: 3 }}>
        Growth Modeling Approaches
      </Typography>
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {modelTypes.map((model, index) => (
          <Grid item xs={12} md={4} key={index}>
            <Card sx={{ height: '100%' }}>
              <CardContent>
                <Typography variant="h6" gutterBottom color="primary">
                  {model.name}
                </Typography>
                <Typography variant="body2" paragraph>
                  {model.description}
                </Typography>
                
                <Typography variant="subtitle2" color="success.main" gutterBottom>
                  Strengths:
                </Typography>
                <List dense>
                  {model.strengths.map((strength, idx) => (
                    <ListItem key={idx} sx={{ py: 0 }}>
                      <ListItemText 
                        primary={strength} 
                        primaryTypographyProps={{ variant: 'body2' }}
                      />
                    </ListItem>
                  ))}
                </List>

                <Typography variant="subtitle2" color="warning.main" gutterBottom>
                  Considerations:
                </Typography>
                <List dense>
                  {model.limitations.map((limitation, idx) => (
                    <ListItem key={idx} sx={{ py: 0 }}>
                      <ListItemText 
                        primary={limitation} 
                        primaryTypographyProps={{ variant: 'body2' }}
                      />
                    </ListItem>
                  ))}
                </List>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Corsican Pine Focus */}
      <Card sx={{ mb: 4 }}>
        <CardContent>
          <Typography variant="h5" gutterBottom>
            Corsican Pine Focus
          </Typography>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Typography variant="h6" gutterBottom>
                Species Characteristics
              </Typography>
              <List>
                <ListItem>
                  <ListItemIcon><NatureIcon color="primary" /></ListItemIcon>
                  <ListItemText 
                    primary="Scientific Name: Pinus nigra subsp. laricio"
                    secondary="Native to Corsica and Italy"
                  />
                </ListItem>
                <ListItem>
                  <ListItemIcon><ScienceIcon color="primary" /></ListItemIcon>
                  <ListItemText 
                    primary="Yield Class: 10-12 m³/ha/year"
                    secondary="Up to 20 m³/ha/year on fertile sites"
                  />
                </ListItem>
                <ListItem>
                  <ListItemIcon><GlobalIcon color="primary" /></ListItemIcon>
                  <ListItemText 
                    primary="Rotation: 50-70 years"
                    secondary="Seed production begins at 25-30 years"
                  />
                </ListItem>
              </List>
            </Grid>
            <Grid item xs={12} md={6}>
              <Typography variant="h6" gutterBottom>
                Site Requirements
              </Typography>
              <Typography variant="body2" paragraph>
                Corsican Pine is well-suited to Norfolk conditions, requiring:
              </Typography>
              <List dense>
                <ListItem>
                  <ListItemText primary="Warm summer climate (optimal 15°C)" />
                </ListItem>
                <ListItem>
                  <ListItemText primary="Well-drained sandy loams" />
                </ListItem>
                <ListItem>
                  <ListItemText primary="Annual precipitation 600mm (Norfolk: 610mm)" />
                </ListItem>
                <ListItem>
                  <ListItemText primary="Drought tolerant once established" />
                </ListItem>
                <ListItem>
                  <ListItemText primary="Susceptible to Dothistroma needle blight" />
                </ListItem>
              </List>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* Technical Implementation */}
      <Card sx={{ mb: 4 }}>
        <CardContent>
          <Typography variant="h5" gutterBottom>
            Technical Implementation
          </Typography>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Typography variant="h6" gutterBottom>
                Backend Architecture
              </Typography>
              <List dense>
                <ListItem>
                  <ListItemText primary="Python FastAPI framework" />
                </ListItem>
                <ListItem>
                  <ListItemText primary="Modular growth model implementations" />
                </ListItem>
                <ListItem>
                  <ListItemText primary="RESTful API design" />
                </ListItem>
                <ListItem>
                  <ListItemText primary="Comprehensive parameter management" />
                </ListItem>
                <ListItem>
                  <ListItemText primary="Climate data integration" />
                </ListItem>
              </List>
            </Grid>
            <Grid item xs={12} md={6}>
              <Typography variant="h6" gutterBottom>
                Frontend Features
              </Typography>
              <List dense>
                <ListItem>
                  <ListItemText primary="React-based user interface" />
                </ListItem>
                <ListItem>
                  <ListItemText primary="Interactive simulation configuration" />
                </ListItem>
                <ListItem>
                  <ListItemText primary="Real-time data visualization" />
                </ListItem>
                <ListItem>
                  <ListItemText primary="Comprehensive results analysis" />
                </ListItem>
                <ListItem>
                  <ListItemText primary="Export capabilities" />
                </ListItem>
              </List>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* Research Foundation */}
      <Card>
        <CardContent>
          <Typography variant="h5" gutterBottom>
            Research Foundation
          </Typography>
          <Typography variant="body1" paragraph>
            This platform is built on extensive research including:
          </Typography>
          <Grid container spacing={2}>
            <Grid item xs={12} md={4}>
              <Paper sx={{ p: 2, textAlign: 'center' }}>
                <Typography variant="h4" color="primary">200+</Typography>
                <Typography variant="body2">Academic Papers Reviewed</Typography>
              </Paper>
            </Grid>
            <Grid item xs={12} md={4}>
              <Paper sx={{ p: 2, textAlign: 'center' }}>
                <Typography variant="h4" color="primary">3</Typography>
                <Typography variant="body2">Modeling Approaches</Typography>
              </Paper>
            </Grid>
            <Grid item xs={12} md={4}>
              <Paper sx={{ p: 2, textAlign: 'center' }}>
                <Typography variant="h4" color="primary">50+</Typography>
                <Typography variant="body2">Species Parameters</Typography>
              </Paper>
            </Grid>
          </Grid>
          
          <Typography variant="body1" paragraph sx={{ mt: 3 }}>
            Key research areas include:
          </Typography>
          <List>
            <ListItem>
              <ListItemText 
                primary="Corsican Pine silviculture and growth characteristics"
                secondary="Forest Research UK and European forestry literature"
              />
            </ListItem>
            <ListItem>
              <ListItemText 
                primary="Process-based forest growth models (3-PG framework)"
                secondary="Landsberg & Waring (1997) and subsequent developments"
              />
            </ListItem>
            <ListItem>
              <ListItemText 
                primary="Allometric relationships for biomass estimation"
                secondary="Species-specific equations for UK conditions"
              />
            </ListItem>
            <ListItem>
              <ListItemText 
                primary="Climate-growth relationships"
                secondary="UK Met Office data and forestry climate studies"
              />
            </ListItem>
          </List>
        </CardContent>
      </Card>
    </Container>
  );
};

export default About;
