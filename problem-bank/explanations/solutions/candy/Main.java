import java.io.*;
import java.util.*;

public class Main {
    static long fewestCandies(int[] ratings) {
        //@ start
        int n = ratings.length;
        int[] candies = new int[n];
        Arrays.fill(candies, 1);
        //@ left
        for (int i = 1; i < n; i++) {
            if (ratings[i] > ratings[i - 1]) candies[i] = candies[i - 1] + 1;
        }
        //@ right
        for (int i = n - 2; i >= 0; i--) {
            if (ratings[i] <= ratings[i + 1]) continue;
            candies[i] = Math.max(candies[i], candies[i + 1] + 1);
        }
        //@ done
        return Arrays.stream(candies).asLongStream().sum();
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] ratings = new int[n];
        for (int i = 0; i < n; i++) ratings[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(fewestCandies(ratings));
    //@ -
    }
}
