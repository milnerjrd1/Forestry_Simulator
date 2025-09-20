import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  AppBar,
  Toolbar,
  Typography,
  Button,
  Box,
  IconButton,
} from '@mui/material';
import {
  Nature as NatureIcon,
  Dashboard as DashboardIcon,
  PlayArrow as SimulationIcon,
  Park as SpeciesIcon,
  Cloud as ClimateIcon,
  Assessment as ResultsIcon,
  Info as InfoIcon,
} from '@mui/icons-material';

const Navbar = () => {
  const navigate = useNavigate();
  const location = useLocation();

  const navItems = [
    { path: '/', label: 'Dashboard', icon: <DashboardIcon /> },
    { path: '/simulation', label: 'Simulation', icon: <SimulationIcon /> },
    { path: '/species', label: 'Species', icon: <SpeciesIcon /> },
    { path: '/climate', label: 'Climate', icon: <ClimateIcon /> },
    { path: '/results', label: 'Results', icon: <ResultsIcon /> },
    { path: '/about', label: 'About', icon: <InfoIcon /> },
  ];

  return (
    <AppBar position="static" elevation={2}>
      <Toolbar>
        <IconButton
          edge="start"
          color="inherit"
          onClick={() => navigate('/')}
          sx={{ mr: 2 }}
        >
          <NatureIcon fontSize="large" />
        </IconButton>
        
        <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
          Pine Forest Growth Simulator
        </Typography>

        <Box sx={{ display: 'flex', gap: 1 }}>
          {navItems.map((item) => (
            <Button
              key={item.path}
              color="inherit"
              startIcon={item.icon}
              onClick={() => navigate(item.path)}
              sx={{
                backgroundColor: location.pathname === item.path ? 'rgba(255,255,255,0.1)' : 'transparent',
                '&:hover': {
                  backgroundColor: 'rgba(255,255,255,0.2)',
                },
              }}
            >
              {item.label}
            </Button>
          ))}
        </Box>
      </Toolbar>
    </AppBar>
  );
};

export default Navbar;
