import React, { useEffect, useState } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  LinearProgress,
  Chip,
  IconButton,
  Tooltip,
} from '@mui/material';
import { Refresh } from '@mui/icons-material';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip as RechartsTooltip,
  ResponsiveContainer,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
} from 'recharts';
import axios from 'axios';
import toast from 'react-hot-toast';

interface LearningAnalytics {
  user_id: number;
  total_cards: number;
  mastered_cards: number;
  learning_cards: number;
  review_cards: number;
  average_accuracy: number;
  study_streak: number;
  last_study_date: string | null;
  performance_trend: number[];
}

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042'];

export const Analytics: React.FC = () => {
  const [analytics, setAnalytics] = useState<LearningAnalytics | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAnalytics();
    
    // Refresh analytics when flashcards are updated
    const handleFlashcardsUpdated = () => {
      fetchAnalytics();
    };
    
    // Refresh analytics when page becomes visible (only if tab was hidden for > 30 seconds)
    let lastHiddenTime = 0;
    const handleVisibilityChange = () => {
      if (!document.hidden) {
        const timeHidden = Date.now() - lastHiddenTime;
        // Only refresh if tab was hidden for more than 30 seconds
        if (timeHidden > 30000) {
          fetchAnalytics();
        }
      } else {
        lastHiddenTime = Date.now();
      }
    };
    
    window.addEventListener('flashcardsUpdated', handleFlashcardsUpdated);
    document.addEventListener('visibilitychange', handleVisibilityChange);
    
    // Refresh every 30 seconds instead of 3 seconds to reduce constant updates
    const interval = setInterval(() => {
      fetchAnalytics();
    }, 30000);
    
    return () => {
      window.removeEventListener('flashcardsUpdated', handleFlashcardsUpdated);
      document.removeEventListener('visibilitychange', handleVisibilityChange);
      clearInterval(interval);
    };
  }, []);

  const fetchAnalytics = async () => {
    try {
      const response = await axios.get('/api/analytics/learning');
      setAnalytics(response.data);
    } catch (error: any) {
      console.error('Analytics error:', error);
      // Analytics now works without login, so just show generic error
      toast.error('Failed to load analytics');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '50vh' }}>
        <LinearProgress sx={{ width: '50%' }} />
      </Box>
    );
  }

  if (!analytics) {
    return (
      <Box sx={{ textAlign: 'center', py: 8 }}>
        <Typography variant="h4" sx={{ mb: 2 }}>
          No Analytics Available
        </Typography>
        <Typography variant="body1" color="text.secondary">
          Start studying to see your learning analytics!
        </Typography>
      </Box>
    );
  }

  const masteryPercentage = analytics.total_cards > 0 
    ? (analytics.mastered_cards / analytics.total_cards) * 100 
    : 0;

  const cardStatusData = [
    { name: 'Mastered', value: analytics.mastered_cards, color: '#00C49F' },
    { name: 'Learning', value: analytics.learning_cards, color: '#FFBB28' },
    { name: 'Review', value: analytics.review_cards, color: '#0088FE' },
  ];

  const performanceData = analytics.performance_trend.map((value, index) => ({
    day: `Day ${index + 1}`,
    accuracy: value * 100,
  }));

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4" sx={{ fontWeight: 'bold' }}>
          Learning Analytics
        </Typography>
        <Tooltip title="Refresh Analytics">
          <IconButton onClick={fetchAnalytics} color="primary">
            <Refresh />
          </IconButton>
        </Tooltip>
      </Box>

      <Grid container spacing={3}>
        {/* Overview Cards */}
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography variant="h6" sx={{ mb: 1 }}>
                Total Cards
              </Typography>
              <Typography variant="h3" sx={{ fontWeight: 'bold' }}>
                {analytics.total_cards}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography variant="h6" sx={{ mb: 1 }}>
                Mastery Rate
              </Typography>
              <Typography variant="h3" sx={{ fontWeight: 'bold', color: 'success.main' }}>
                {Math.round(masteryPercentage)}%
              </Typography>
              <LinearProgress
                variant="determinate"
                value={masteryPercentage}
                sx={{ mt: 1, height: 8, borderRadius: 4 }}
              />
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography variant="h6" sx={{ mb: 1 }}>
                Average Accuracy
              </Typography>
              <Typography variant="h3" sx={{ fontWeight: 'bold', color: 'primary.main' }}>
                {Math.round(analytics.average_accuracy * 100)}%
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography variant="h6" sx={{ mb: 1 }}>
                Study Streak
              </Typography>
              <Typography variant="h3" sx={{ fontWeight: 'bold', color: 'secondary.main' }}>
                {analytics.study_streak}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                days
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Card Status Distribution - Pie Chart */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" sx={{ mb: 2 }}>
                Card Status Distribution
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={cardStatusData}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {cardStatusData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <RechartsTooltip />
                </PieChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>

        {/* Card Status Distribution - Bar Chart */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" sx={{ mb: 2 }}>
                Card Status (Bar Chart)
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={cardStatusData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <RechartsTooltip />
                  <Bar dataKey="value">
                    {cardStatusData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>

        {/* Performance Trend - Line Chart */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" sx={{ mb: 2 }}>
                Performance Trend
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={performanceData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="day" />
                  <YAxis />
                  <RechartsTooltip />
                  <Line
                    type="monotone"
                    dataKey="accuracy"
                    stroke="#8884d8"
                    strokeWidth={2}
                  />
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>

        {/* Performance Trend - Bar Chart */}
        {performanceData.length > 0 && (
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" sx={{ mb: 2 }}>
                  Performance Trend (Bar Chart)
                </Typography>
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={performanceData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="day" />
                    <YAxis />
                    <RechartsTooltip />
                    <Bar dataKey="accuracy" fill="#8884d8" />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </Grid>
        )}

        {/* Learning Progress */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" sx={{ mb: 2 }}>
                Learning Progress
              </Typography>
              <Grid container spacing={2}>
                <Grid item xs={12} sm={4}>
                  <Box sx={{ textAlign: 'center' }}>
                    <Typography variant="h4" sx={{ fontWeight: 'bold', color: 'success.main' }}>
                      {analytics.mastered_cards}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Mastered Cards
                    </Typography>
                    <Chip
                      label="Completed"
                      color="success"
                      size="small"
                      sx={{ mt: 1 }}
                    />
                  </Box>
                </Grid>
                <Grid item xs={12} sm={4}>
                  <Box sx={{ textAlign: 'center' }}>
                    <Typography variant="h4" sx={{ fontWeight: 'bold', color: 'warning.main' }}>
                      {analytics.learning_cards}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Learning Cards
                    </Typography>
                    <Chip
                      label="In Progress"
                      color="warning"
                      size="small"
                      sx={{ mt: 1 }}
                    />
                  </Box>
                </Grid>
                <Grid item xs={12} sm={4}>
                  <Box sx={{ textAlign: 'center' }}>
                    <Typography variant="h4" sx={{ fontWeight: 'bold', color: 'info.main' }}>
                      {analytics.review_cards}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Review Cards
                    </Typography>
                    <Chip
                      label="Due for Review"
                      color="info"
                      size="small"
                      sx={{ mt: 1 }}
                    />
                  </Box>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};
